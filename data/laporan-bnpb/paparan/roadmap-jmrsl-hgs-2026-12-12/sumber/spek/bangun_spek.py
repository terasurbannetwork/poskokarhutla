"""Spek paparan Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS, 12 Desember 2026.

Arah (chat 12 Des 2026, pemilik "Ya, mulai"): deck pendek berisi timeline, risiko BNPB bekerja sama dengan mereka beserta
penanganannya, apa saja yang bisa BNPB realisasikan, dan laporan tiap tiga bulan. PIC, target, dan tenggat berstatus usulan.
"""
import json
import sys
from pathlib import Path

V = int(sys.argv[1]) if len(sys.argv) > 1 else 12   # 12 = dua belas bulan, empat laporan; 6 = enam bulan, dua laporan (pemilik 12 Des 2026)
CEPAT = V == 6
SUB = 'Timeline 6 bulan, Januari sampai Juni 2027' if CEPAT else 'Timeline 12 bulan, Januari sampai Desember 2027'

AKAR = Path(__file__).resolve().parents[1]
ALUR = AKAR.parent / 'proyek-alur-data-111226'
BNPB = 'Badan Nasional Penanggulangan Bencana'

tema = json.loads((ALUR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['jmrsl'] = {
    'judul': 'Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS',
    'subjudul': SUB,
    'judul_pendek': 'Roadmap Kerja Sama JMRSL dan PT HGS',
    'nama_berkas': 'Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS (%d Bulan) {DDMMYY}' % V,
    'batas_halaman_isi': None, 'lampiran': '',
    'kata_kunci': ['BNPB', 'JMRSL', 'Universitas Chiba', 'PT HGS', 'radar satelit', 'roadmap', 'Sentinel Asia'],
    'cakupan_sampul': 'pimpinan BNPB'}
tema['slide']['komponen']['baris_rekomendasi'].update(tinggi_maks_pt=80, kepala_tinggi_pt=21, warna_garis_kepala='tint.netral.pita')  # tiga keputusan mengisi tinggi slide, kepala setinggi tabel lain
tema['slide']['tipografi']['kepala_kolom'].update(ukuran_pt=10, kapital=False, spasi_huruf_pt=0)
tema['slide']['tipografi']['rincian_rekomendasi'].update(ukuran_pt=5.1)
tema['slide']['tipografi']['judul_kolom_pita'].update(ukuran_pt=8.5)
tema['slide']['tipografi']['isi_pita'].update(ukuran_pt=7.6)  # mesin membesarkan sampai dua kali; rincian tetap di bawah judul langkah
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_SAMPUL = 'Foto: JMRSL Universitas Chiba, pesawat tanpa awak JX-1 pembawa radar'
KR_TUTUP = 'Foto: BNPB, rapat koordinasi lintas lembaga di Jawa Timur, 23 Oktober 2026'
kredit = {'foto/jx1-terbang.jpg': KR_SAMPUL, 'foto/kris-rakor-jatim.jpg': KR_TUTUP,
          'foto/aceh-sebelum.jpg': 'Citra: JAXA lewat Sentinel Asia, diolah JMRSL', 'foto/aceh-sesudah.jpg': 'Citra: JAXA lewat Sentinel Asia, diolah JMRSL', 'foto/aceh-genangan.jpg': 'Peta: JMRSL Universitas Chiba',
          'foto/pelatihan-buku.jpg': 'Sampul buku SAR Image Processing with Python, Josaphat Tetuko Sri Sumantyo', 'foto/gerak-tanah.jpg': 'Peta: JMRSL Universitas Chiba, gempa Kumamoto 28 Juli 2026'}
for n in ('ringkas', 'realisasi', 'timeline', 'laporan', 'cepat', 'risiko'):
    kredit[f'foto/g-{n}.png'] = 'Grafis: BNPB'
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')


def pus(id_, penulis, singkat, tahun, judul, url):
    return {'id': id_, 'type': 'dataset', 'author': [{'literal': penulis, 'singkatan': singkat}], 'issued': {'date-parts': [[tahun]]},
            'title': judul, 'URL': url, 'verifikasi': 'primer', 'note': ''}


PUS = [pus('hgs', 'PT Herdento Global Solusi dan JMRSL Universitas Chiba', 'PT HGS dan JMRSL', 2026,
           'Bahan paparan CP-SAR dan JMRSLPro untuk BNPB, 1 Desember 2026', 'https://www.cr.chiba-u.jp/lab/Josaphat-laboratory/'),
       pus('sa', 'Sentinel Asia', 'Sentinel Asia', 2026, 'Halaman permintaan darurat Lewotobi 2025, Aceh–Sumatra 2025, dan Flores 2026',
           'https://sentinel-asia.org/EO/2026/article20260815ID.html'),
       pus('roadmap', BNPB, 'BNPB', 2026, 'Usulan roadmap kerja sama BNPB dengan JMRSL dan PT HGS, Desember 2026', 'https://bnpb.go.id/')]
(AKAR / 'pustaka.json').write_text(json.dumps(PUS, ensure_ascii=False, indent=1), encoding='utf-8')

ANGKA = {}


def A(kunci, nilai, satuan, pustaka, sumber, tanggal, keyakinan='resmi'):
    ANGKA[kunci] = {'nilai': nilai, 'satuan': satuan, 'pustaka': pustaka, 'sumber': sumber, 'keyakinan': keyakinan, 'tanggal_data': tanggal}
    return '{{angka:%s}}' % kunci


S_HGS = 'Bahan paparan PT HGS dan JMRSL untuk BNPB, 1 Des 2026'
S_SA = 'Sentinel Asia, halaman permintaan darurat, diakses 12 Des 2026'
S_US = 'Usulan Tim Ahli dan Tim Sus IT BNPB, 12 Des 2026'
A('tawaran.jumlah', 9, 'tawaran', 'hgs', S_HGS, '2026-12-01')
A('tawaran.jalan', 3, 'tawaran', 'roadmap', S_US, '2026-12-12')
t_cmin = A('citra.alos_tercepat', 4, 'hari', 'sa', S_SA + '; Aceh–Sumatra 2025', '2026-12-12')
t_cmax = A('citra.alos_terlama', 10, 'hari', 'sa', S_SA + '; Lewotobi 2025', '2026-12-12')
(AKAR / 'data/angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')

K_MIT = ('JMRSL adalah Josaphat Microwave Remote Sensing Laboratory di Universitas Chiba, Jepang. PT HGS adalah PT Herdento Global Solusi, mitra JMRSL di Indonesia.')
K_SA = 'Sentinel Asia adalah kerja sama negara Asia Pasifik yang membagikan citra satelit saat bencana.'
K_US = 'Jumlah analis dan jadwal masih berupa usulan.'


def bebas(pesan, judul, sumber, ket, g, jenis_slide='panel'):
    bentuk = 'temuan' if '{{angka:' in judul else 'deskriptif'
    return {'jenis': 'bebas', 'jenis_slide': jenis_slide, 'judul_bentuk': bentuk, 'cut_off': False, 'pesan': pesan, 'judul': judul,
            'sumber': sumber, 'keterangan': ket,
            'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/{g}.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]}


def tv(*a, **k):
    x = bebas(*a, **k)
    m = x.pop('modul')[0]
    x.update(jenis='temuan-visual', rasio=1.0, utama={'judul': '', 'tanpa_kepala': True, 'ikon': 'lembaga', 'foto': m['foto'], 'kolom_foto': 1})
    return x


slide = [
    {'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.8,
     'subjudul': SUB,
     'foto': 'foto/jx1-terbang.jpg', 'kredit': KR_SAMPUL, 'kota': 'Jakarta',
     'penyaji': {'nama': 'Tim Ahli dan Tim Sus IT BNPB', 'jabatan': BNPB}, 'tanpa_kepada': 'pemilik 12 Des 2026: hapus', 'tanpa_tanggal': 'pemilik 12 Des 2026: hapus'},
    {'jenis': 'daftar-isi'},
    bebas('Ringkasan', 'BNPB dapat {{sorot:menjalankan tiga program}} JMRSL dan PT HGS ' + ('dalam enam bulan' if CEPAT else 'pada 2027') + ' dengan syarat petanya lolos uji lapangan',
          'Bahan PT HGS dan JMRSL, 1 Des 2026; Sentinel Asia, diakses 12 Des 2026', f'{K_MIT} BRIN adalah Badan Riset dan Inovasi Nasional. {K_US}', 'g-ringkas', 'navigasi') | {'pil_judul': 'Ringkasan'},
    tv('Program', f'Tim mengusulkan {{{{sorot:pelaksanaan tiga dari sembilan program mitra}}}} pada ' + ('Januari sampai Juni 2027' if CEPAT else '2027 dan uji terbatas untuk tiga program lainnya'),
          S_HGS, 'Mitra mengusulkan tujuh program dan memaparkan balon stratosfer serta mikrosatelit sebagai rencana. JMRSLPro adalah perangkat lunak pengolah citra radar. '
          'PSInSAR adalah metode pengukuran gerak tanah dari rangkaian citra radar. CP-SAR adalah radar yang dapat menembus awan. AirNav adalah pengelola navigasi penerbangan. BPBD adalah badan penanggulangan bencana daerah. ' + K_US, 'g-realisasi', 'tabel'),
    bebas('Timeline', 'Tiga program utama berjalan {{sorot:Januari sampai Juni 2027}} dengan dua laporan triwulanan' if CEPAT
          else 'Tiga program utama berjalan {{sorot:sepanjang 2027}}, sedangkan uji terbatas menunggu persetujuan pimpinan',
          S_US, 'PIC adalah penanggung jawab kegiatan. ' + ('Tahap lanjutan adalah uji AI Disaster dan indeks turbulensi serta kajian radar pesawat udara. ' if CEPAT else
          'Dalops adalah layar pemantauan Pengendalian Operasi BNPB. ') + K_US, 'g-timeline'),
    tv('Laporan triwulanan', ('Dua' if CEPAT else 'Empat') + ' laporan triwulanan memuat hasil setiap kegiatan dan {{sorot:menjadi dasar keputusan pimpinan}}',
       S_US, 'Salah satu perangkat lunak gratis adalah SNAP dari Badan Antariksa Eropa. BNPB menetapkan batas akurasi sebelum pelaksanaan uji peta. ' + K_US,
       'g-laporan', 'tabel'),
    bebas('Kecepatan citra', f'Citra ALOS untuk peta JMRSL tersedia {t_cmin} sampai {t_cmax} hari setelah bencana, {{{{sorot:sedangkan citra radar lain lebih cepat}}}}',
       'Sentinel Asia, diakses 12 Des 2026; bahan PT HGS, 1 Des 2026; RRI, 8 Sep 2026',
       'ALOS adalah satelit radar Jepang; EOS milik India dan Sentinel milik Eropa. Kedua citra Aceh–Sumatra mencakup wilayah yang berbeda. '
       'BRIN mengajukan permintaan citra untuk ketiga bencana ini; BNPB juga merupakan anggota Sentinel Asia dan dapat mengajukan permintaan sendiri.', 'g-cepat', 'grafik'),
    tv('Risiko', 'Risiko tertinggi terletak pada {{sorot:penguasaan data wilayah Indonesia dan akurasi peta}} yang belum teruji',
       'UU 11/2019; PP 11/2018; Permenhan 3/2024; pedoman Sentinel Asia (2017); bahan PT HGS (2026)',
       K_SA + ' Dit. KPOD adalah Direktorat Koordinasi Pengendalian Operasi Darurat. Pusdatinkom adalah Pusat Data, Informasi, dan Komunikasi Kebencanaan. '
       'InaRISK adalah peta risiko bencana BNPB. Tingkat risiko adalah penilaian tim.', 'g-risiko', 'tabel'),
    {'jenis': 'rekomendasi', 'jenis_slide': 'rekomendasi', 'judul_bentuk': 'deskriptif', 'pesan': 'Keputusan yang diminta', 'cut_off': False, 'keputusan': True,
     'skala_huruf': 1.15,
     'judul': 'Pelaksanaan kerja sama mulai Januari 2027 memerlukan {{sorot:tiga keputusan pimpinan BNPB}}',
     'sumber': S_US, 'keterangan': K_MIT + ' Unit penanggung jawab dan tenggat masih berupa usulan.',
     'pita': {'label': 'Dokumen yang BNPB perlukan dari JMRSL dan PT HGS pada Januari 2027', 'nada': 'data', 'skala': 1.35, 'kolom': [
         {'ikon': 'ringkasan', 'judul': 'Data peta asli', 'isi': 'Data digital peta Flores dan Aceh beserta metode pengolahannya.'},
         {'ikon': 'satu-data', 'judul': 'Penawaran tertulis', 'isi': 'Harga lisensi dan pelatihan serta hak BNPB atas data dan peta.'},
         {'ikon': 'lembaga', 'judul': 'Profil perusahaan', 'isi': 'Legalitas PT HGS dan hubungan kerjanya dengan JMRSL Universitas Chiba.'}]},
     'rekomendasi': [
         {'kode': 'K-1', 'jenis': 'regulasi', 'ikon': 'ringkasan', 'langkah': 'Penunjukan penanggung jawab',
          'rincian': 'Satu pejabat mengoordinasikan kerja sama dan menyusun laporan triwulanan kepada pimpinan.',
          'lembaga': ['Kepala BNPB'], 'waktu': '100-hari', 'tenggat': 'Akhir Desember 2026', 'dasar': 'slide 5',
          'risiko': 'Mitra menghubungi banyak unit dan hasilnya tidak tercatat.'},
         {'kode': 'K-2', 'jenis': 'data', 'ikon': 'satu-data', 'langkah': 'Uji akurasi peta Flores dan Aceh',
          'rincian': 'Tim membandingkan peta JMRSL dengan data lapangan dan melaporkan hasilnya pada akhir Maret 2027.',
          'lembaga': ['Pusdatinkom', 'Dit. KPOD'], 'waktu': '2026-2027', 'tenggat': 'Akhir Maret 2027', 'dasar': 'slide 7',
          'risiko': 'BNPB memakai peta yang ketepatannya belum terbukti.'},
         {'kode': 'K-3', 'jenis': 'regulasi', 'ikon': 'lembaga', 'langkah': 'Telaah hukum bersama BRIN',
          'rincian': 'Telaah menjadi dasar perjanjian data dan perizinan yang BNPB tandatangani pada akhir Maret 2027.',
          'lembaga': ['Biro Hukum, Organisasi, dan Kerja Sama', 'BRIN'], 'waktu': '2026-2027', 'tenggat': 'Mulai Januari, tanda tangan Maret 2027', 'dasar': 'slide 8',
          'risiko': 'BNPB kehilangan kendali atas data atau melanggar aturan izin.'}]},
    {'jenis': 'penutup', 'foto': 'foto/kris-rakor-jatim.jpg', 'kredit': KR_TUTUP,
     'laporan': 'Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS, paparan kepada pimpinan BNPB'},
]
CATATAN = {
    'Ringkasan': 'JMRSL dan PT HGS memaparkan sembilan program. Tim mengusulkan pelaksanaan tiga program pada ' + ('Januari sampai Juni 2027' if CEPAT else '2027') + ', yaitu peta tanggap darurat berbasis radar satelit, pelatihan analis, dan '
                 'pemantauan gerak tanah. Syaratnya, peta mitra lolos uji dengan data lapangan BNPB.',
    'Program': 'Tim membagi sembilan program berdasarkan bukti dalam bahan mitra. Kelompok hijau sudah memiliki alat dan metode, kelompok oranye masih berupa prototipe' + (' dan menunggu keputusan dalam Laporan 2' if CEPAT else '') + ', dan kelompok abu-abu belum siap digunakan.',
    'Timeline': ('Triwulan pertama untuk uji peta dan perjanjian, sedangkan triwulan kedua untuk pelatihan, penggunaan peta, dan penyusunan usulan tahap lanjutan. Pimpinan menerima dua laporan, lalu menetapkan kelanjutan kerja sama '
                 'pada akhir Juni 2027.') if CEPAT else ('Triwulan pertama untuk uji peta dan perjanjian, triwulan kedua untuk pelatihan, triwulan ketiga untuk uji terbatas, dan triwulan keempat untuk '
                 'evaluasi serta keputusan kelanjutan.'),
    'Laporan': 'Baris pada slide ini sama dengan baris pada timeline. Setiap laporan terdiri atas dua halaman sehingga pimpinan dapat membandingkan kemajuan dan mengambil keputusan.',
    'Kecepatan': 'Pada tiga bencana, citra ALOS untuk peta JMRSL tersedia empat sampai sepuluh hari setelah kejadian, sedangkan citra radar lain tersedia lebih cepat. Karena itu, BNPB mengajukan '
                 'empat syarat teknis. Kedua citra Aceh–Sumatra mencakup wilayah yang berbeda sehingga angkanya menunjukkan ketersediaan, bukan perbandingan mutu.',
    'Risiko': 'Tiga risiko berada pada tingkat tinggi, yaitu penguasaan data oleh pihak luar, ketentuan nonkomersial Sentinel Asia, dan akurasi peta. Setiap risiko memiliki mitigasi dan usulan PIC.',
    'Keputusan': 'Tim memohon tiga keputusan pimpinan, yaitu penunjukan penanggung jawab, uji akurasi peta Flores dan Aceh, serta telaah hukum bersama BRIN.'}
SERI = {'Ringkasan': 'ringkas', 'Program': 'realisasi', 'Timeline': 'timeline', 'Kecepatan': 'cepat', 'Risiko': 'risiko', 'Laporan': 'laporan', 'Keputusan': 'keputusan'}
for x in slide:
    for k, v in CATATAN.items():
        if (x.get('pesan') or '').startswith(k):
            x['catatan_pembicara'] = v
            x['seri'] = SERI[k]
spek = {'_catatan': 'Dibangun dari spek/bangun_spek.py.',
        'arah': 'Arah 12 Des 2026: timeline, risiko bekerja sama dengan mitra, yang bisa BNPB realisasikan, laporan tiap tiga bulan; deck pendek dan segera.',
        'pesan_kunci': 'BNPB menjalankan tiga dari sembilan program mitra pada 2027, dengan syarat peta lolos uji lapangan dan data tetap milik BNPB.',
        'judul_dokumen': tema['kajian']['jmrsl']['judul'], 'ukuran_keterangan_pt': 8.0, 'subjek_dokumen': 'Paparan roadmap kepada pimpinan BNPB',
        'format': 'kajian', 'kajian': 'jmrsl', 'tanggal': '2026-12-12', 'cut_off': '12 Des 2026', 'horizon_label': {'100-hari': 'Desember 2026', '2026-2027': 'Januari 2027'},
        'bagian': [{'judul': 'Program Kerja Sama', 'label': 'Program', 'halaman_tetap': [4]},
                   {'judul': 'Timeline dan Laporan', 'label': 'Timeline dan Laporan', 'halaman_tetap': [5, 6]},
                   {'judul': 'Risiko dan Mitigasi', 'label': 'Risiko', 'halaman_tetap': [7, 8]},
                   {'judul': 'Keputusan Pimpinan', 'label': 'Keputusan', 'halaman_tetap': [9]}],
        'slide': slide}
(AKAR / 'spek/jmrsl-121226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek', len(slide), 'halaman')
