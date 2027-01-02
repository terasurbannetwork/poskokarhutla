"""Spek paparan Progres Bantuan Stimulan Rumah Rusak dan Hunian Tetap di Tiga Provinsi, 22 Desember 2026.

Bahan: PPTX Kedeputian Bidang RR "HUNTAP PROGRESS BANTUAN STIMULAN RUMAH 3 PROVINSI (UPDATE KABAN)" (15 slide tampil).
Pemilik 22 Des 2026: "Buatkan model paparan kita". Angka dihitung gambar/bangun_huntap.py -> data/nt/angka_huntap.json.
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
JUDUL = 'Bantuan Stimulan Rumah Rusak'
SUB = 'Di Tiga Provinsi: Aceh, Sumatera Utara, Sumatera Barat'
RRB = 'Kedeputian Bidang Rehabilitasi dan Rekonstruksi'

tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['huntap'] = {
    'judul': JUDUL, 'subjudul': SUB, 'judul_pendek': 'Bantuan Stimulan Rumah Rusak',
    'nama_berkas': 'Paparan Progres Bantuan Stimulan Rumah Rusak dan Huntap {DDMMYY}', 'batas_halaman_isi': None, 'lampiran': 'ABCDEFGH',
    'kata_kunci': ['BNPB', 'bantuan stimulan', 'rumah rusak', 'hunian tetap', 'Siklon Senyar', 'Aceh', 'Sumatera Utara', 'Sumatera Barat'],
    'cakupan_sampul': 'Provinsi Aceh, Sumatera Utara dan Sumatera Barat'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_SAMPUL = 'Foto: Kedeputian Bidang RR BNPB, hunian tetap di Langkat, Sumatera Utara, 2026'
KR_TUTUP = 'Foto: BNPB, Kepala BNPB menemui warga di Subulussalam, 17 November 2026'
KR_KRIS = 'Foto: BNPB, rapat koordinasi lintas lembaga di Jawa Timur, 23 Oktober 2026'
GB = 'Grafis: BNPB'
kredit = {'foto/huntap-langkat.jpg': KR_SAMPUL, 'foto/bnpb-subulussalam-171126.jpg': KR_TUTUP}
FT = 'Grafis: BNPB; foto Kedeputian Bidang RR BNPB, 2026'
for n in ('real', 'rekap3', 'aceh', 'sumut', 'sumbar', 'rkp', 'salur', 'pa', 'psu', 'psb', '2027', 'k1', 'k2'):
    kredit[f'foto/p-{n}.png'] = FT if n in ('rkp', 'pa', 'psu', 'psb') else GB
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')
(AKAR / 'pustaka.json').write_text(json.dumps([{'id': 'rr', 'type': 'dataset', 'author': [{'literal': 'Badan Nasional Penanggulangan Bencana', 'singkatan': 'BNPB'}],
    'issued': {'date-parts': [[2026]]}, 'title': 'Bantuan Stimulan Rumah Rusak di Provinsi Aceh, Sumatera Utara dan Sumatera Barat, 22 Desember 2026',
    'URL': 'https://bnpb.go.id/', 'verifikasi': 'primer', 'note': ''}], ensure_ascii=False, indent=1), encoding='utf-8')

SBR = 'Kedeputian Bidang Rehabilitasi dan Rekonstruksi BNPB, 22 Desember 2026'
ANGKA = {}


def A(kunci, nilai, satuan):
    ANGKA[kunci] = {'nilai': nilai, 'satuan': satuan, 'pustaka': 'rr', 'sumber': SBR, 'keyakinan': 'resmi', 'tanggal_data': '2026-12-22'}
    return '{{angka:%s}}' % kunci



def bebas(pesan, judul, ket, g, jenis_slide='panel', sumber=SBR):
    return {'jenis': 'bebas', 'jenis_slide': jenis_slide, 'judul_bentuk': 'temuan' if '{{angka:' in judul else 'deskriptif', 'cut_off': False,
            'pesan': pesan, 'judul': judul, 'sumber': sumber, 'keterangan': ket.strip(),
            'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/{g}.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]}


def tv(*a, **k):
    x = bebas(*a, **k)
    m = x.pop('modul')[0]
    x.update(jenis='temuan-visual', rasio=1.0, utama={'judul': '', 'tanpa_kepala': True, 'ikon': 'lembaga', 'foto': m['foto'], 'kolom_foto': 1})
    return x


KS = 'RS adalah rusak sedang. RR adalah rusak ringan. '
KH = 'Huntap adalah hunian tetap. '
KP = 'Data realisasi progres merupakan laporan dari penyedia dan belum dilengkapi oleh dokumen pendukung.'
RSRR = 'Rekap Realisasi Anggaran Bantuan Stimulan Rumah Rusak Sedang (RS) dan Rusak Ringan (RR) '
PLK = 'Rekap Pelaksanaan Huntap In Situ/Relokasi Mandiri '
slide = [
    {'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.8, 'subjudul': SUB, 'foto': 'foto/huntap-langkat.jpg', 'kredit': KR_SAMPUL, 'kota': 'Jakarta',
     'penyaji': {'nama': RRB, 'jabatan': 'Badan Nasional Penanggulangan Bencana'}, 'tanpa_kepada': 'pola paparan standar 301126: tanpa pil Disampaikan kepada'},
    {'jenis': 'daftar-isi'},
    {'jenis': 'pembatas-seksi', 'bagian': 1},
    tv('Laporan realisasi anggaran', 'Laporan Realisasi Anggaran {{sorot:Perbaikan Kerusakan Rumah}}', 'T adalah triliun rupiah. M adalah miliar rupiah.', 'p-real', 'grafik'),
    bebas('Rekap rencana dan realisasi', 'Rekap Rencana dan Realisasi Anggaran {{sorot:Bantuan Stimulan Rumah Rusak Tiga Provinsi}}', KS, 'p-rekap3', 'tabel'),
    tv('RS dan RR di Aceh', RSRR + '{{sorot:di Provinsi Aceh}}', KS + 'Abu-abu di peta berarti kabupaten/kota tidak ada di tabel.', 'p-aceh', 'panel'),
    bebas('RS dan RR di Sumatera Utara', RSRR + '{{sorot:di Provinsi Sumatera Utara}}', KS + 'Abu-abu di peta berarti kabupaten/kota tidak ada di tabel.', 'p-sumut', 'tabel'),
    tv('RS dan RR di Sumatera Barat', RSRR + '{{sorot:di Provinsi Sumatera Barat dan Total Tiga Provinsi}}', KS + 'Abu-abu di peta berarti kabupaten/kota tidak ada di tabel.', 'p-sumbar', 'panel'),
    {'jenis': 'pembatas-seksi', 'bagian': 2},
    tv('Rekapitulasi huntap', 'Rekapitulasi Huntap In Situ/Relokasi Mandiri {{sorot:Pascabencana Siklon Senyar Tiga Provinsi}}', KH + 'APIP adalah aparat pengawasan intern pemerintah.', 'p-rkp', 'grafik'),
    bebas('Penyaluran rusak berat', 'Rekap Penyaluran Bantuan Stimulan Rumah Rusak Kategori Rusak Berat (RB) {{sorot:Kabupaten/Kota di Tiga Provinsi}}', KH, 'p-salur', 'tabel'),
    tv('Pelaksanaan huntap Aceh', PLK + '{{sorot:Aceh}}', KP, 'p-pa', 'panel'),
    bebas('Pelaksanaan huntap Sumatera Utara', PLK + '{{sorot:Sumatera Utara}}', KP, 'p-psu', 'tabel'),
    tv('Pelaksanaan huntap Sumatera Barat', PLK + '{{sorot:Sumatera Barat}}', KP, 'p-psb', 'panel'),
    {'jenis': 'pembatas-seksi', 'bagian': 3},
    bebas('Target penyaluran 2027', 'Target Penyaluran Bantuan Stimulan Kategori Rusak Berat (RB)/Hunian Tetap (Huntap) {{sorot:Tahun Anggaran 2027}}', KH, 'p-2027', 'tabel'),
    {'jenis': 'pembatas-seksi', 'bagian': 4},
    tv('Catatan dan kendala RR dan RS', 'Catatan dan Kendala Pelaksanaan Bantuan Stimulan {{sorot:Rumah Rusak Kategori RR dan RS}}',
       KS + 'PIC adalah penanggung jawab. SK adalah surat keputusan. BNBA adalah data menurut nama dan alamat.', 'p-k1', 'grafik'),
    bebas('Catatan dan kendala huntap', 'Catatan dan Kendala Pelaksanaan Huntap {{sorot:serta\u00a0Tindak\u00a0Lanjut\u00a0Pelaksanaan}}', KH + 'PIC adalah penanggung jawab. TA adalah tahun anggaran.', 'p-k2', 'panel'),
    {'jenis': 'penutup', 'foto': 'foto/bnpb-subulussalam-171126.jpg', 'kredit': KR_TUTUP, 'laporan': JUDUL + ' di Tiga Provinsi: Aceh, Sumatera Utara, Sumatera Barat'}]

SERI = {1: 'anggaran', 2: 'huntap', 3: 'rencana', 4: 'kendala'}
b = 0
for x in slide:
    if x['jenis'] == 'pembatas-seksi':
        b = x['bagian']
    elif b and x['jenis'] != 'penutup':
        x['seri'] = SERI[b]
(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')
spek = {'_catatan': 'Dibangun dari spek/bangun_spek.py.',
        'arah': 'Pemilik 22 Des 2026: menyusun ulang bahan Kedeputian Bidang RR ke model paparan BNPB tanpa mengurangi isi.',
        'pesan_kunci': 'Laporan bantuan stimulan rumah rusak, isi persis bahan Kedeputian Bidang RR.',
        'judul_dokumen': JUDUL, 'subjek_dokumen': SUB, 'tanpa_alur': 'pemilik 22 Des 2026: isi dan urutan persis bahan kedeputian; tindak lanjut tampil di slide 19',
        'format': 'kajian', 'kajian': 'huntap', 'tanggal': '2026-12-22', 'cut_off': '22 Des 2026',
        'bagian': [{'judul': 'Realisasi Anggaran Bantuan Rumah Rusak', 'label': 'Anggaran'}, {'judul': 'Penyaluran dan Progres Hunian Tetap', 'label': 'Hunian tetap'},
                   {'judul': 'Kebutuhan Tahun Anggaran 2027', 'label': 'Kebutuhan 2027'}, {'judul': 'Kendala dan Tindak Lanjut', 'label': 'Tindak lanjut'}],
        'slide': slide}
(AKAR / 'spek' / 'huntap-stimulan-221226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek ditulis,', len(slide), 'halaman')
