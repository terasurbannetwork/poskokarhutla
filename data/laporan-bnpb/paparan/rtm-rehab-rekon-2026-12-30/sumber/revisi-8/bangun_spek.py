"""Spek paparan Rapat Tingkat Menteri 30 Desember 2026: Percepatan Rehabilitasi dan Rekonstruksi Sumatera dan NTT.

Bahan: PPTX Deputi Bidang RR "Bahan RTM Desember" yang sudah dikoreksi (Revisi 1). Pemilik 29 Des 2026:
"buat deck versi kita, polish; konten per slidenya sama, desainnya bagusin". Diagram: gambar/bangun_rtm.py.
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
JUDUL = 'Progres Rehabilitasi dan Rekonstruksi Pascabencana Sumatera dan NTT'
SUB = ''
ACARA = ('Rapat Koordinasi Tingkat Menteri Penetapan Rencana Induk PRRP Sumatera Hasil Pemutakhiran Tahap Pertama '
         'dan Percepatan Pemulihan Pascabencana Gempa Flores Provinsi NTT')

tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['rtm'] = {
    'judul': JUDUL, 'subjudul': SUB, 'judul_pendek': 'Progres Rehabilitasi dan Rekonstruksi',
    'nama_berkas': 'Bahan RTM Desember {DDMMYY}', 'batas_halaman_isi': None, 'lampiran': 'ABCDEFGH',
    'kata_kunci': ['BNPB', 'rehabilitasi dan rekonstruksi', 'Rencana Induk', 'hunian tetap', 'hibah', 'Siklon Senyar', 'gempa Flores', 'Lewotobi Laki-laki'],
    'cakupan_sampul': 'Provinsi Aceh, Sumatera Utara, Sumatera Barat, dan Nusa Tenggara Timur'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_SAMPUL = 'Foto: Kedeputian Bidang RR BNPB, hunian tetap di Langkat, Sumatera Utara, 2026'
KR_TUTUP = 'Foto: BNPB, Kepala BNPB menemui warga di Subulussalam, 17 November 2026'
kredit = {'foto/huntap-langkat.jpg': KR_SAMPUL, 'foto/bnpb-subulussalam-171126.jpg': KR_TUTUP}
FT = 'Grafis: BNPB; foto Kedeputian Bidang RR BNPB, 2026'
for n in 'butuh umum anggaran anggaran27 salur progres tantangan csr hibah evaluasi isu1 jitupasna rusak usulan isu2 lewotobi'.split():
    kredit[f'foto/g-{n}.png'] = FT if n in ('umum', 'anggaran', 'anggaran27') else 'Grafis: BNPB; sampul Rencana Induk, Kementerian PPN/Bappenas' if n == 'butuh' else 'Grafis: BNPB'
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')
(AKAR / 'pustaka.json').write_text(json.dumps([{'id': 'rr', 'type': 'dataset', 'author': [{'literal': 'Badan Nasional Penanggulangan Bencana', 'singkatan': 'BNPB'}],
    'issued': {'date-parts': [[2026]]}, 'title': 'Bahan Rapat Tingkat Menteri Percepatan Rehabilitasi dan Rekonstruksi, 30 Desember 2026',
    'URL': 'https://bnpb.go.id/', 'verifikasi': 'primer', 'note': ''}], ensure_ascii=False, indent=1), encoding='utf-8')
ANGKA = {}


def A(k, v, sat):
    ANGKA[k] = {'nilai': v, 'satuan': sat, 'pustaka': 'rr', 'sumber': S30, 'keyakinan': 'resmi', 'tanggal_data': '2026-12-30'}
    return '{{angka:%s}}' % k


KD = 'Kedeputian Bidang Rehabilitasi dan Rekonstruksi BNPB, '
S30, S29 = KD + '30 Desember 2026', KD + '29 Desember 2026'


def bebas(pesan, judul, ket, g, jenis_slide='panel', sumber=S30):
    judul = '\u00a0'.join(judul.rsplit(' ', 1))   # baris terakhir judul tidak menyisakan satu kata
    return {'jenis': 'bebas', 'jenis_slide': jenis_slide, 'judul_bentuk': 'deskriptif', 'cut_off': False,
            'pesan': pesan, 'judul': judul, 'sumber': sumber, 'keterangan': ket.strip(),
            'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/g-{g}.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]}


def tv(*a, **k):
    x = bebas(*a, **k)
    m = x.pop('modul')[0]
    x.update(jenis='temuan-visual', rasio=1.0, utama={'judul': '', 'tanpa_kepala': True, 'ikon': 'lembaga', 'foto': m['foto'], 'kolom_foto': 1})
    return x


RR = 'RR adalah rehabilitasi dan rekonstruksi. '
KH = 'Huntap adalah hunian tetap. '
RK = 'Renduk PRRP adalah Rencana Induk Percepatan Rehabilitasi dan Rekonstruksi Pascabencana. '
KL = 'K/L adalah kementerian/lembaga. '
slide = [
    {'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.8, 'subjudul': SUB, 'foto': 'foto/huntap-langkat.jpg', 'kredit': KR_SAMPUL, 'kota': 'Jakarta',
     'penyaji': {'nama': 'Letnan Jenderal TNI Dr. Kristomei Sianturi, S.Sos., M.Si. (Han)', 'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'}, 'tanpa_kepada': 'pola paparan standar 301126: tanpa pil Disampaikan kepada'},
    {'jenis': 'daftar-isi'},
    {'jenis': 'pembatas-seksi', 'bagian': 1},
    tv('Kebutuhan RR', 'Kebutuhan Pemulihan Pascabencana Siklon Senyar {{sorot:Berdasarkan Jitupasna}}', RR + 'Jitupasna adalah Pengkajian Kebutuhan Pascabencana. PRRP adalah Percepatan Rehabilitasi dan Rekonstruksi Pascabencana. DED adalah rancangan teknis terperinci. KAK adalah kerangka acuan kerja. ' + KL, 'butuh', 'grafik'),
    bebas('Gambaran umum RR', 'Gambaran Umum Penanganan Pascabencana {{sorot:Tiga Provinsi di Sumatera}}', RR, 'umum', 'panel'),
    tv('Anggaran bantuan stimulan', 'Realisasi Anggaran Dana Stimulan {{sorot:Pembangunan dan Perbaikan Rumah Tahun Anggaran 2026}}', f'Bantuan per unit: rusak berat Rp{A("rb", 70, "juta rupiah")} juta, rusak sedang Rp{A("rs", 30, "juta rupiah")} juta, rusak ringan Rp{A("rr", 15, "juta rupiah")} juta.', 'anggaran', 'grafik'),
    bebas('Penyaluran rusak berat', 'Penyaluran Bantuan Stimulan {{sorot:Pembangunan Rumah Rusak Berat In Situ/Relokasi Mandiri Tahun Anggaran 2026}}', 'Abu-abu di peta berarti kabupaten/kota tidak ada di tabel.', 'salur', 'tabel'),
    tv('Progres huntap', 'Progres Pembangunan Rumah Rusak Berat {{sorot:In Situ/Relokasi Mandiri}}', KH + 'APIP adalah aparat pengawasan intern pemerintah.', 'progres', 'panel'),
    bebas('Kebutuhan 2027', 'Kebutuhan Anggaran Dana Stimulan {{sorot:Pembangunan dan Perbaikan Rumah Tahun 2027}}', KH, 'anggaran27', 'grafik'),
    tv('Tantangan dan tindak lanjut', 'Tantangan Percepatan Rehabilitasi dan Rekonstruksi {{sorot:Pascabencana Perumahan}}', KH + 'SK adalah surat keputusan. PIC adalah penanggung jawab.', 'tantangan', 'grafik'),
    tv('Sinergi CSR', 'Sinergi Lintas K/L dan Mitra: {{sorot:Percepatan Rehabilitasi dan Rekonstruksi Sektor Permukiman}}', KH + KL + 'CSR adalah tanggung jawab sosial perusahaan. Bagian "selesai/total" menghitung unit dengan progres penuh.', 'csr', 'tabel',
       sumber='Rekapitulasi pembangunan Huntap CSR Buddha Tzu Chi, Kementerian PKP, 20 Desember 2026'),
    bebas('Usulan hibah', 'Daerah yang Mengusulkan {{sorot:Hibah Rehabilitasi dan Rekonstruksi}}', 'Jumlah mencerminkan daftar daerah pada masing-masing tahapan proses dalam usulan hibah. e-Konsul adalah konsultasi elektronik. e-Prop adalah proposal elektronik.', 'hibah', 'panel'),
    tv('Alokasi hibah 2026', 'Alokasi Hibah RR Daerah Terdampak Siklon Senyar di Wilayah Sumatera {{sorot:Tahun 2026 yang Tidak Terealisasi oleh Kemenkeu}}', RR + 'Alokasi di halaman ini untuk kejadian bencana sebelum Siklon Senyar; usulan hibah Siklon Senyar ada di halaman sebelumnya.', 'evaluasi', 'grafik'),
    bebas('Isu strategis Sumatera', 'Isu Strategis Percepatan Rehabilitasi dan Rekonstruksi {{sorot:Pascabencana Wilayah Sumatera Tahun Anggaran 2027}}', KH + RR + RK + KL, 'isu1', 'tabel'),
    {'jenis': 'pembatas-seksi', 'bagian': 2},
    bebas('Kebutuhan pemulihan NTT', 'Rekapitulasi Kebutuhan Jitupasna {{sorot:dan Proporsi per Sektor}}', 'Jitupasna adalah Pengkajian Kebutuhan Pascabencana.', 'jitupasna', 'grafik', sumber=S29),
    tv('Kerusakan rumah NTT', 'Rekapitulasi Kerusakan Aset Fisik {{sorot:dan Sebaran Rumah Terdampak}}', 'Abu-abu di peta berarti kabupaten di luar tujuh kabupaten terdampak yang didata.', 'rusak', 'tabel'),
    bebas('Usulan bantuan NTT', 'Usulan Bantuan Stimulan Rumah Rusak {{sorot:Pascabencana Gempa Flores}}', RR, 'usulan', 'panel'),
    tv('Isu strategis NTT', 'Isu Strategis Percepatan Rehabilitasi dan Rekonstruksi {{sorot:Pascabencana Wilayah NTT Tahun Anggaran 2027}}', RR + KH + 'DSP adalah Dana Siap Pakai. PSU adalah prasarana dan sarana serta utilitas umum. Monev adalah monitoring dan evaluasi.', 'isu2', 'grafik'),
    {'jenis': 'pembatas-seksi', 'bagian': 3},
    tv('Lewotobi', 'Kepastian Pembiayaan Hunian Tetap {{sorot:Penyintas Erupsi Gunung Lewotobi Laki-laki}}', KH + RR + 'RTM adalah Rapat Tingkat Menteri. DSP adalah Dana Siap Pakai. DIPA adalah Daftar Isian Pelaksanaan Anggaran. PSU adalah prasarana dan sarana serta utilitas umum.', 'lewotobi', 'panel'),
    {'jenis': 'penutup', 'foto': 'foto/bnpb-subulussalam-171126.jpg', 'kredit': KR_TUTUP, 'laporan': JUDUL}]

SERI = {1: 'sumatera', 2: 'flores', 3: 'lewotobi'}
b = 0
for x in slide:
    if x['jenis'] == 'pembatas-seksi':
        b = x['bagian']
    elif b and x['jenis'] != 'penutup':
        x['seri'] = SERI[b]
(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')
spek = {'_catatan': 'Dibangun dari spek/bangun_spek.py.',
        'arah': 'Pemilik 29 Des 2026: menyusun ulang bahan RTM Kedeputian Bidang RR ke desain paparan BNPB, isi per slide sama.',
        'pesan_kunci': 'Bahan Rapat Tingkat Menteri percepatan rehabilitasi dan rekonstruksi, isi sama dengan bahan Kedeputian Bidang RR yang sudah dikoreksi.',
        'judul_dokumen': JUDUL, 'subjek_dokumen': 'Progres rehabilitasi dan rekonstruksi pascabencana', 'tanpa_alur': 'pemilik 29 Des 2026: isi dan urutan per slide sama dengan bahan kedeputian; keputusan yang diminta tampil di slide isu strategis',
        'format': 'kajian', 'kajian': 'rtm', 'tanggal': '2026-12-30', 'cut_off': '30 Des 2026',
        'bagian': [{'judul': 'Progres Pemulihan Pascabencana Siklon Senyar di Tiga Provinsi', 'label': 'Sumatera'},
                   {'judul': 'Progres Pemulihan Pascabencana Gempa Bumi Flores di\u00a0Provinsi\u00a0NTT', 'label': 'Gempa Flores'},
                   {'judul': 'Progres Pemulihan Pascabencana Erupsi Gunung Lewotobi\u00a0Laki-laki', 'label': 'Lewotobi'}],
        'slide': slide}
(AKAR / 'spek' / 'rtm-rehab-301226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek ditulis,', len(slide), 'halaman')
