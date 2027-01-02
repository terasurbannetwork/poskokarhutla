"""Spek paparan Progres Bantuan Stimulan Rumah Rusak dan Hunian Tetap di Tiga Provinsi, 22 Desember 2026.

Bahan: PPTX Kedeputian Bidang RR "HUNTAP PROGRESS BANTUAN STIMULAN RUMAH 3 PROVINSI (UPDATE KABAN)" (15 slide tampil).
Pemilik 22 Des 2026: "Buatkan model paparan kita". Angka dihitung gambar/bangun_huntap.py -> data/nt/angka_huntap.json.
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
G = json.loads((AKAR / 'data/nt/angka_huntap.json').read_text(encoding='utf-8'))
JUDUL = 'Progres Bantuan Stimulan Rumah Rusak dan Hunian Tetap'
SUB = 'Pemulihan Pascabencana Siklon Senyar di Tiga Provinsi: Aceh, Sumatera Utara, Sumatera Barat'
RRB = 'Kedeputian Bidang Rehabilitasi dan Rekonstruksi'

tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['huntap'] = {
    'judul': JUDUL, 'subjudul': SUB, 'judul_pendek': 'Bantuan Rumah Rusak dan Hunian Tetap',
    'nama_berkas': 'Paparan Progres Bantuan Stimulan Rumah Rusak dan Huntap {DDMMYY}', 'batas_halaman_isi': None, 'lampiran': 'ABCDEFGH',
    'kata_kunci': ['BNPB', 'bantuan stimulan', 'rumah rusak', 'hunian tetap', 'Siklon Senyar', 'Aceh', 'Sumatera Utara', 'Sumatera Barat'],
    'cakupan_sampul': 'Provinsi Aceh, Sumatera Utara, dan Sumatera Barat'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_SAMPUL = 'Foto: Kedeputian Bidang RR BNPB, hunian tetap di Langkat, Sumatera Utara, 2026'
KR_TUTUP = 'Foto: BNPB, Kepala BNPB menemui warga di Subulussalam, 17 November 2026'
KR_KRIS = 'Foto: BNPB, rapat koordinasi lintas lembaga di Jawa Timur, 23 Oktober 2026'
GB = 'Grafis: BNPB'
kredit = {'foto/huntap-langkat.jpg': KR_SAMPUL, 'foto/bnpb-subulussalam-171126.jpg': KR_TUTUP, 'foto/kris-rakor-jatim.jpg': KR_KRIS,
          'foto/g-kris.png': 'Grafis: BNPB, prinsip kerja KRIS', 'foto/g-pesan.png': 'Foto latar: Kedeputian Bidang RR BNPB, Aceh Timur, Juni 2026',
          'foto/g-rekap.png': 'Grafis: BNPB; foto Kedeputian Bidang RR BNPB, 2026', 'foto/g-pa.png': 'Grafis: BNPB; foto Kedeputian Bidang RR BNPB, Juni 2026'}
for n in ('ringkas', 'real', 'aceh', 'ss', 'salur', 'ps', '2027', 'k1', 'k2'):
    kredit[f'foto/g-{n}.png'] = GB
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')
(AKAR / 'pustaka.json').write_text(json.dumps([{'id': 'rr', 'type': 'dataset', 'author': [{'literal': 'Badan Nasional Penanggulangan Bencana', 'singkatan': 'BNPB'}],
    'issued': {'date-parts': [[2026]]}, 'title': 'Bantuan Stimulan Rumah Rusak di Provinsi Aceh, Sumatera Utara, dan Sumatera Barat, 22 Desember 2026',
    'URL': 'https://bnpb.go.id/', 'verifikasi': 'primer', 'note': ''}], ensure_ascii=False, indent=1), encoding='utf-8')

SBR = 'Kedeputian Bidang Rehabilitasi dan Rekonstruksi BNPB, 22 Desember 2026'
ANGKA = {}


def A(kunci, nilai, satuan):
    ANGKA[kunci] = {'nilai': nilai, 'satuan': satuan, 'pustaka': 'rr', 'sumber': SBR, 'keyakinan': 'resmi', 'tanggal_data': '2026-12-22'}
    return '{{angka:%s}}' % kunci


t_tot = A('rr.tot', round(G['tot_t'], 2), 'triliun rupiah').replace('}}', '|fmt=2}}')
t_unit = A('rr.unit', G['tot_unit'], 'rumah')
t_p2 = A('rr.p2', G['persen2'], 'persen')
t_su = A('rr.su', G['unit_su'], 'rumah')
t_sb = A('rr.sb', G['unit_sb'], 'rumah')
t_sel = A('rr.selesai', G['selesai'], 'unit')
t_pro = A('rr.proses', G['proses'], 'unit')
t_rb = A('rr.rb', G['rb_unit'], 'hunian tetap')
t_kab = A('rr.kabrb', G['kab_rb'], 'kabupaten/kota')
t_sa = A('rr.selaceh', G['selesai_aceh'], 'unit')
t_ssu = A('rr.selsu', G['selesai_su'], 'unit')
t_ssb = A('rr.selsb', G['selesai_sb'], 'unit')
t_bt = A('rr.butuh', G['butuh'], 'unit')
t_btt = A('rr.butuht', round(G['butuh_t'], 2), 'triliun rupiah').replace('}}', '|fmt=2}}')

t_15, t_30, t_70 = A('rr.n15', 15, 'juta rupiah'), A('rr.n30', 30, 'juta rupiah'), A('rr.n70', 70, 'juta rupiah')
t_lgs = A('rr.langsa', 49, 'unit')
K_RS = f'Bantuan stimulan bernilai Rp{t_15} juta untuk rumah rusak ringan dan Rp{t_30} juta untuk rumah rusak sedang. '
K_HT = 'Hunian tetap in situ dibangun di lokasi asal; relokasi mandiri dibangun di lokasi baru. '
K_LAP = 'Data progres berasal dari laporan penyedia dan menunggu dokumen pendukung. '


def bebas(pesan, judul, ket, g, jenis_slide='panel', sumber=SBR):
    return {'jenis': 'bebas', 'jenis_slide': jenis_slide, 'judul_bentuk': 'temuan' if '{{angka:' in judul else 'deskriptif', 'cut_off': False,
            'pesan': pesan, 'judul': judul, 'sumber': sumber, 'keterangan': ket.strip(),
            'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/{g}.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]}


def tv(*a, **k):
    x = bebas(*a, **k)
    m = x.pop('modul')[0]
    x.update(jenis='temuan-visual', rasio=1.0, utama={'judul': '', 'tanpa_kepala': True, 'ikon': 'lembaga', 'foto': m['foto'], 'kolom_foto': 1})
    return x


slide = [
    {'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.8, 'subjudul': SUB, 'foto': 'foto/huntap-langkat.jpg', 'kredit': KR_SAMPUL, 'kota': 'Jakarta',
     'penyaji': {'nama': RRB, 'jabatan': 'Badan Nasional Penanggulangan Bencana'}, 'tanpa_kepada': 'pola paparan standar 301126: tanpa pil Disampaikan kepada'},
    {'jenis': 'daftar-isi'},
    {'jenis': 'pembatas-seksi', 'bagian': 1},
    bebas('Ringkasan progres bantuan rumah rusak', 'BNPB menyalurkan seluruh pagu bantuan 2026 ke daerah dan {{sorot:mengawal percepatan pembangunan hunian tetap}}',
          'PIC adalah penanggung jawab yang ditunjuk BNPB. Penyedia adalah pelaksana pembangunan hunian tetap. BNPB adalah Badan Nasional Penanggulangan Bencana.', 'g-ringkas', 'navigasi'),
    tv('Realisasi anggaran bantuan', f'BNPB mentransfer Rp{t_tot} triliun untuk {t_unit} rumah rusak, {{{{sorot:setara dengan seluruh pagu anggaran}}}}',
       'Realisasi berarti transfer dari BNPB ke pemerintah daerah. ' + K_RS + f'Bantuan rumah rusak berat bernilai Rp{t_70} juta.', 'g-real', 'tabel'),
    bebas('Bantuan rusak sedang dan ringan di Aceh', f'Aceh Tamiang dan Aceh Utara menerima {t_p2} persen bantuan rumah {{{{sorot:rusak sedang dan ringan di Aceh}}}}',
          K_RS + 'Nilai di label peta menjumlahkan kedua kategori.', 'g-aceh', 'peta'),
    tv('Bantuan rusak sedang dan ringan di Sumatera Utara dan Sumatera Barat', f'Bantuan rusak sedang dan ringan menjangkau {t_su} rumah di Sumatera Utara dan {t_sb} rumah {{{{sorot:di Sumatera Barat}}}}',
       K_RS + 'Tanda strip berarti kabupaten/kota tidak menerima bantuan pada kategori itu.', 'g-ss', 'tabel'),
    {'jenis': 'pembatas-seksi', 'bagian': 2},
    tv('Rekapitulasi hunian tetap', f'Penyedia menyelesaikan {t_sel} unit hunian tetap dan {{{{sorot:sedang membangun}}}} {t_pro} unit di tiga provinsi',
          K_HT + 'Setiap tahap di diagram dihitung terpisah.', 'g-rekap', 'grafik'),
    bebas('Penyaluran bantuan rusak berat', f'BNPB menyalurkan dana {t_rb} hunian tetap {{{{sorot:ke}}}} {t_kab} {{{{sorot:kabupaten/kota di tiga provinsi}}}}',
       'Hunian tetap mengganti rumah yang rusak berat. Data penyaluran sampai Kamis, 17 Desember 2026. ' + f'*Nilai Aceh Tengah dan Aceh Timur dihitung dari jumlah unit dikali Rp{t_70} juta.', 'g-salur', 'tabel'),
    tv('Progres hunian tetap di Aceh', f'Aceh menyelesaikan {t_sa} unit hunian tetap, {{{{sorot:terbanyak di Aceh Tamiang dan Bireuen}}}}',
          K_LAP + 'Jumlah pelaksanaan Aceh Timur dan Pidie Jaya dihitung ulang dari rinciannya. ' + K_HT, 'g-pa', 'tabel'),
    bebas('Progres hunian tetap di Sumatera Utara dan Sumatera Barat', f'Sumatera Utara menyelesaikan {t_ssu} unit dan Sumatera Barat {t_ssb} unit, {{{{sorot:terbanyak di Tapanuli Selatan dan Agam}}}}',
       K_LAP + K_HT, 'g-ps', 'tabel'),
    {'jenis': 'pembatas-seksi', 'bagian': 3},
    bebas('Target penyaluran 2027', f'BNPB membutuhkan Rp{t_btt} triliun untuk membiayai {t_bt} hunian tetap {{{{sorot:pada tahun anggaran 2027}}}}',
          f'*Kota Langsa sudah menerima dana {t_lgs} unit pada 2026, sedangkan usulannya masih direviu, sehingga nilainya mengurangi jumlah rencana Aceh. '
          'Rencana 2027 adalah usulan yang sudah direviu dikurangi penyaluran 2026. Penyaluran Tapanuli Utara dan Tapanuli Tengah mengikuti data penyaluran per 17 Desember 2026.', 'g-2027', 'panel'),
    {'jenis': 'pembatas-seksi', 'bagian': 4},
    tv('Catatan dan kendala rusak sedang dan ringan', 'Kelengkapan dokumen dan kendala lapangan {{sorot:menentukan kecepatan perbaikan rumah rusak sedang dan ringan}}',
       'Serapan adalah penggunaan dana oleh daerah, berbeda dari transfer BNPB ke daerah. PIC adalah penanggung jawab dari BNPB. SK adalah surat keputusan. NIK adalah Nomor Induk Kependudukan. KK adalah Kartu Keluarga.', 'g-k1', 'grafik'),
    bebas('Kendala dan tindak lanjut hunian tetap', 'BNPB menyalurkan dana dan menunjuk pengawas di tiap provinsi {{sorot:untuk mempercepat hunian tetap}}',
          'Mensesneg adalah Menteri Sekretaris Negara. Mendagri adalah Menteri Dalam Negeri. Kepmendagri adalah Keputusan Menteri Dalam Negeri. Kepka adalah Keputusan Kepala. PIC adalah penanggung jawab dari BNPB.', 'g-k2', 'panel'),
    {'jenis': 'bebas', 'tanpa_kepala_slide': True, 'pembatas': True, 'cut_off': False, 'pesan': 'Fokus berikutnya',
     'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-pesan.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]},
    {'jenis': 'temuan-visual', 'jenis_slide': 'grafik', 'judul_bentuk': 'deskriptif', 'cut_off': False, 'pesan': 'KRIS: kekuatan ada pada pilinan pusat dan daerah',
     'judul': 'Percepatan hunian tetap bertumpu pada {{sorot:pilinan pusat dan daerah}}, seperti empat untai yang dipilin menjadi satu tali',
     'sumber': 'Prinsip kerja KRIS BNPB; BNPB, Desember 2026',
     'keterangan': 'KRIS adalah Kolaborasi, Responsif, Integratif, dan Sinkronisasi, cara kerja BNPB dalam setiap penanganan bencana.',
     'foto_sisi': {'foto': 'foto/kris-rakor-jatim.jpg', 'sisi': 'kanan', 'lebar': 0.33, 'keterangan': 'Pusat dan daerah menyusun langkah bersama', 'kredit': KR_KRIS},
     'susun': 'vertikal', 'tinggi': [0.46, 0.54], 'rasio': 1.0,
     'utama': [{'judul': 'Empat untai KRIS', 'ikon': 'lembaga', 'kolom_teks': {'mode': 'kartu', 'huruf_maks': 13, 'kolom': [
         {'judul': 'Kolaborasi', 'ikon': 'lembaga', 'isi': 'Pusat dan daerah bekerja bersama.'},
         {'judul': 'Responsif', 'ikon': 'peringatan', 'isi': 'PIC mengawasi tiap provinsi.'},
         {'judul': 'Integratif', 'ikon': 'satu-data', 'isi': 'Daerah memakai satu pedoman teknis.'},
         {'judul': 'Sinkronisasi', 'ikon': 'kalender', 'isi': 'Dana tersalur, rumah dibangun.'}]}},
         {'judul': 'Rope analogy: untai yang dipilin lebih kuat daripada untai yang lepas', 'ikon': 'ringkasan',
          'foto': [{'berkas': 'foto/g-kris.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]},
    {'jenis': 'penutup', 'foto': 'foto/bnpb-subulussalam-171126.jpg', 'kredit': KR_TUTUP, 'laporan': JUDUL + ' di Aceh, Sumatera Utara, dan Sumatera Barat'}]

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
        'pesan_kunci': 'Dana bantuan rumah rusak 2026 sudah berada di daerah; pembangunan hunian tetap perlu dipercepat dan 2027 membutuhkan Rp1,86 triliun.',
        'judul_dokumen': JUDUL, 'subjek_dokumen': SUB, 'tanpa_alur': 'tindak lanjut tampil di slide 4 dan slide 17 sesuai bahan kedeputian',
        'format': 'kajian', 'kajian': 'huntap', 'tanggal': '2026-12-22', 'cut_off': '22 Des 2026',
        'bagian': [{'judul': 'Realisasi Anggaran Bantuan Rumah Rusak', 'label': 'Anggaran'}, {'judul': 'Penyaluran dan Progres Hunian Tetap', 'label': 'Hunian tetap'},
                   {'judul': 'Kebutuhan Tahun Anggaran 2027', 'label': 'Kebutuhan 2027'}, {'judul': 'Kendala dan Tindak Lanjut', 'label': 'Tindak lanjut'}],
        'slide': slide}
(AKAR / 'spek' / 'huntap-stimulan-221226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek ditulis,', len(slide), 'halaman')
