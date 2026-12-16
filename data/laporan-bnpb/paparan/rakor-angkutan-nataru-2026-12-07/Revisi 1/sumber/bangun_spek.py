"""Spek paparan Kepala BNPB, Rakor Persiapan Penyelenggaraan Angkutan Natal 2026 dan Tahun Baru 2027 (dipimpin Menteri Perhubungan), 7 Des 2026.
Turunan deck Rakor Nataru 011226 Revisi 11 (pemilik 6 Des 2026: "Paparan yg terakhir ... ubah ke sini dengan data terupdate"); hanya versi lengkap.

Arah: guideline penyusunan paparan (30 Nov 2026, 18 slide; lima pertanyaan: lokasi prioritas dan dasarnya, bahaya dan keterpaparan,
tindakan sebelum Nataru, dukungan siap dan kekurangannya, penanggung jawab dan keputusan). Pola deck = standar paparan Hidromet Basah
301126 (sampul, daftar isi, KRIS, pembatas bab, ringkasan Executive Summary, diagram HTML per slide, penutup berfoto).
Isi hanya dari data sistem; yang harus diminta ke unit lain ditulis "perlu verifikasi" (pemilik 30 Nov 2026).
Angka diagram dihitung gambar/bangun_gambar.py -> data/nt/angka_gambar.json; judul memakai token dari berkas itu.
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
G = json.loads((AKAR / 'data/nt/angka_gambar.json').read_text(encoding='utf-8'))

tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['nataru'] = {
    'judul': 'Antisipasi dan Kesiapan Penanganan Bencana Selama Nataru 2026/2027',
    'subjudul': 'Rapat Koordinasi Persiapan Penyelenggaraan Angkutan Natal 2026 dan Tahun Baru 2027',
    'judul_pendek': 'Kesiapan Bencana Nataru 2026/2027',
    'nama_berkas': 'Paparan Kepala BNPB Rakor Angkutan Nataru {DDMMYY}',
    'batas_halaman_isi': None, 'lampiran': 'ABCDEFGHIJKL',
    'kata_kunci': ['BNPB', 'Nataru', 'Natal', 'Tahun Baru', 'kesiapsiagaan', 'angkutan', 'Kementerian Perhubungan'],
    'cakupan_sampul': 'kementerian, lembaga, dan operator angkutan Natal dan Tahun Baru'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_KABAN = 'Foto: Arifmuttaqin/Wikimedia Commons (CC BY-SA 4.0); Gereja Katedral Jakarta menjelang malam'
KR_KRIS = 'Foto: BNPB, rapat koordinasi lintas lembaga di Jawa Timur, 23 Oktober 2026'
KR_TAMIANG = 'Foto: Blek/Wikimedia Commons (CC BY 2.0); malam Tahun Baru di Bundaran HI Jakarta'
GB = 'Grafis: BNPB'
kredit = {'foto/katedral-natal.jpg': KR_KABAN, 'foto/kris-rakor-jatim.jpg': KR_KRIS, 'foto/kembang-api-bundaran-hi.jpg': KR_TAMIANG,
          'foto/g-kris.png': 'Grafis: BNPB, prinsip kerja KRIS'}
for n in tuple(f'lb{i:02d}' for i in range(1, 18)) + ('stok', 'lprov1', 'lprov2', 'longsor', 'geologi', 'ringkas', 'waktu', 'lalu', 'peta', 'sumatra', 'jawa', 'balinusra', 'kalimantan', 'sulawesi', 'malpap', 'simpul', 'wisata',
          'kerja', 'kekuatan', 'logistik', 'skenario', 'posko', 'keputusan'):
    kredit[f'foto/g-{n}.png'] = GB
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')


def pus(id_, penulis, singkat, tahun, judul, url):
    return {'id': id_, 'type': 'dataset', 'author': [{'literal': penulis, 'singkatan': singkat}], 'issued': {'date-parts': [[tahun]]},
            'title': judul, 'URL': url, 'verifikasi': 'primer', 'note': ''}


BNPB = 'Badan Nasional Penanggulangan Bencana'
BMKG = 'Badan Meteorologi, Klimatologi, dan Geofisika'
PUS = [pus('bmkg-pdch', BMKG, 'BMKG', 2026, 'Peringatan Dini Curah Hujan Bulanan Desember 2026, diakses 30 November 2026',
           'https://www.bmkg.go.id/peringatan-dini/curah-hujan/bulanan'),
       pus('laphar', BNPB, 'BNPB', 2026, 'Laporan harian Direktorat Pengendalian Operasi, 29 November sampai 5 Desember 2026', 'https://bnpb.go.id/'),
       pus('dibi', BNPB, 'BNPB', 2026, 'Data dan Informasi Bencana Indonesia', 'https://dibi.bnpb.go.id/'),
       pus('pusdalops', BNPB, 'BNPB', 2026, 'Status siaga darurat menurut laporan harian Direktorat Pengendalian Operasi, 29 November sampai 5 Desember 2026', 'https://bnpb.go.id/'),
       pus('logistik', BNPB, 'BNPB', 2026, 'Data logistik dan peralatan BNPB, 29 November 2026', 'https://bnpb.go.id/'),
       pus('inarisk', BNPB, 'BNPB', 2026, 'InaRISK: Indeks Risiko Bencana Indonesia dan penduduk terpapar', 'https://inarisk.bnpb.go.id/'),
       pus('sphere', 'Sphere Association', 'Sphere', 2018, 'The Sphere Handbook 2018', 'https://spherestandards.org/handbook/')]
(AKAR / 'pustaka.json').write_text(json.dumps(PUS, ensure_ascii=False, indent=1), encoding='utf-8')

ANGKA = {}


def A(kunci, nilai, satuan, pustaka, sumber, tanggal, keyakinan='resmi'):
    ANGKA[kunci] = {'nilai': nilai, 'satuan': satuan, 'pustaka': pustaka, 'sumber': sumber, 'keyakinan': keyakinan, 'tanggal_data': tanggal}
    return '{{angka:%s}}' % kunci


S_BMKG = 'BMKG, Peringatan Dini Curah Hujan Bulanan Desember 2026, diakses 30 November 2026'
S_LAP = 'Laporan harian Dit. Pengendalian Operasi BNPB, 29 November sampai 5 Desember 2026'
S_DIBI = 'DIBI BNPB, 20 Desember 2025 sampai 5 Januari 2026'
S_PUSD = 'Laporan harian BNPB, status siaga darurat, 5 Desember 2026'
S_LOG = 'Data logistik dan peralatan BNPB, 29 November 2026'
T = '2026-11-30'
t_kab = A('bmkg.kab', G['N_KAB'], 'kabupaten/kota', 'bmkg-pdch', S_BMKG, T)
t_awas = A('bmkg.awas', G['N_AWAS'], 'kabupaten/kota', 'bmkg-pdch', S_BMKG, T)
t_sum = A('bmkg.awas_sumatra', G['reg_awas']['Sumatra'], 'kabupaten/kota', 'bmkg-pdch', S_BMKG, T)
t_sum_b = A('lap.belum_sumatra', G['reg_belum']['Sumatra'], 'kabupaten/kota', 'laphar', S_LAP, '2026-12-05')
t_jw = A('bmkg.awas_jawa', G['reg_awas']['Jawa'], 'kabupaten/kota', 'bmkg-pdch', S_BMKG, T)
t_kb = A('bmkg.awas_kalbar', G['prov_awas']['Kalimantan Barat'], 'kabupaten/kota', 'bmkg-pdch', S_BMKG, T)
t_nl = A('lalu.kejadian', G['NL_TOT'], 'kejadian', 'dibi', S_DIBI, '2026-01-05')
t_ls = A('longsor.tinggi', 80, 'kecamatan', 'dibi', 'Sistem BNPB, prakiraan cepat longsor, hujan 7 hari sampai 27 November 2026', '2026-11-28')
t_ga = A('ga.siaga', 5, 'gunung api', 'dibi', 'PVMBG, status gunung api, diarsipkan Pusdalops BNPB', '2026-11-30')
t_nlk = A('lalu.kab', G['NL_KAB'], 'kabupaten/kota', 'dibi', S_DIBI, '2026-01-05')

KET_PB = 'BNPB adalah Badan Nasional Penanggulangan Bencana. BPBD adalah Badan Penanggulangan Bencana Daerah.'
KET_LV = 'Level BMKG diberikan per kecamatan; kab/kota dihitung pada level tertingginya dan tidak sama dengan status darurat.'
V = 'Keterpaparan dan usulan antisipasi diverifikasi bersama BPBD sebelum lokasi ditetapkan.'
KET_IRBI = 'IRBI adalah kelas risiko dasar InaRISK 2025; zona bahaya menghitung penduduk, belum termasuk pengunjung.'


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
              'subjudul': 'Rapat Koordinasi Persiapan Angkutan Natal 2026 dan Tahun Baru 2027',
              'foto': 'foto/katedral-natal.jpg', 'kredit': KR_KABAN, 'kota': 'Jakarta',
              'penyaji': {'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)',
                          'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'},
              'tanpa_kepada': 'pola paparan standar 301126: tanpa pil Disampaikan kepada'})
slide.append({'jenis': 'daftar-isi'})
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'grafik', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'KRIS: kekuatan ada pada pilinan pusat dan daerah',
    'judul': 'Pengamanan Nataru bertumpu pada {{sorot:pilinan pusat dan daerah}}, seperti empat untai yang dipilin menjadi satu tali',
    'sumber': 'Prinsip kerja KRIS BNPB; BNPB, 17 November 2026',
    'keterangan': 'KRIS adalah Kolaborasi, Responsif, Integratif, dan Sinkronisasi, cara kerja BNPB dalam setiap penanganan bencana. ' + KET_PB,
    'foto_sisi': {'foto': 'foto/kris-rakor-jatim.jpg', 'sisi': 'kanan', 'lebar': 0.33,
                  'keterangan': 'Rapat koordinasi lintas lembaga, Jawa Timur, 23 Oktober 2026', 'kredit': KR_KRIS},
    'susun': 'vertikal', 'tinggi': [0.5, 0.5], 'rasio': 1.0,
    'utama': [{'judul': 'Empat untai KRIS', 'ikon': 'lembaga', 'kolom_teks': {'mode': 'kartu', 'huruf_maks': 15, 'kolom': [
        {'judul': 'Kolaborasi', 'ikon': 'lembaga', 'isi': 'Kementerian, lembaga, TNI, Polri, dan pemerintah daerah bekerja untuk satu tujuan.'},
        {'judul': 'Responsif', 'ikon': 'peringatan', 'isi': 'Peringatan dini segera diubah menjadi pemeriksaan lokasi dan tindakan di lapangan.'},
        {'judul': 'Integratif', 'ikon': 'satu-data', 'isi': 'Data lokasi dipadukan dengan data posko dalam satu laporan.'},
        {'judul': 'Sinkronisasi', 'ikon': 'kalender', 'isi': 'Jadwal operasi dan peran setiap instansi diselaraskan selama Nataru.'}]}},
        {'judul': 'Rope analogy: untai yang dipilin lebih kuat daripada untai yang lepas', 'ikon': 'ringkasan',
         'foto': [{'berkas': 'foto/g-kris.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# bab 1
slide.append(bebas('Ringkasan: Nataru jatuh pada puncak musim hujan',
                   'Nataru 2026/2027 jatuh pada puncak musim hujan, maka Rakor perlu {{sorot:menyepakati lokasi prioritas}} beserta pengampunya',
                   'BMKG, Desember 2026; DIBI BNPB; laporan harian BNPB, 5 Desember 2026; logistik BNPB, 29 November 2026',
                   'Nomor slide di kanan tiap temuan menunjuk rincian datanya. Nataru adalah Natal dan Tahun Baru. KK adalah kepala keluarga. ' + KET_PB,
                   'g-ringkas', 'navigasi', 'deskriptif'))
slide.append(bebas('Periode kesiapan dan kegiatan masyarakat',
                   f'Pekerjaan antisipasi harus tuntas sebelum perjalanan Natal, karena selama Nataru lalu tercatat {t_nl} kejadian, {{{{sorot:sekitar sepuluh per hari}}}}',
                   'DIBI BNPB, Nataru 2025/2026; data logistik BNPB, 29 November 2026',
                   'Tanggal operasi setiap instansi mengikuti konfirmasi instansi itu sendiri dan tidak disamakan dengan kalender BNPB. '
                   'Grafik bawah memuat kejadian hidrometeorologi basah yang memenuhi ambang bencana DIBI.',
                   'g-waktu', 'grafik'))
slide.append(bebas('Pelajaran Nataru lalu',
                   f'Pada Nataru lalu, {t_nl} kejadian hidrometeorologi basah melanda {t_nlk} kab/kota, {{{{sorot:terbanyak di Jawa}}}}',
                   S_DIBI,
                   'Periode Nataru lalu dihitung 20 Desember 2025 sampai 5 Januari 2026. Data DIBI tahun berjalan masih dapat bertambah oleh laporan susulan. '
                   'DIBI adalah Data dan Informasi Bencana Indonesia milik BNPB.',
                   'g-lalu', 'grafik'))
slide.append(bebas('Peta nasional lokasi prioritas',
                   f'BMKG memperingatkan curah hujan tinggi di {t_kab} kab/kota pada Desember, dengan {t_awas} kab/kota {{{{sorot:berlevel Awas}}}}',
                   'BMKG, Desember 2026; laporan harian BNPB, 5 Desember 2026',
                   KET_LV + ' Lingkaran hitam menandai kab/kota yang banjirnya belum dilaporkan surut per 5 Desember. Nomor lokasi adalah titik awal penelusuran '
                   'dan tidak menunjukkan peringkat risiko; kategori tindakan diperiksa ulang setelah verifikasi BPBD. ' + KET_IRBI,
                   'g-peta', 'peta'))

# bab 2
WIL = [('Sumatra', f'Di Sumatra, {t_sum} kab/kota berlevel Awas dan {t_sum_b} kab/kota {{{{sorot:masih menangani banjir}}}} menjelang Nataru', 'g-sumatra'),
       ('Jawa', f'Jawa memiliki {t_jw} kab/kota berlevel Awas, termasuk {{{{sorot:koridor wisata Puncak dan Dieng}}}}, tempat longsor Banjarnegara menewaskan lima jiwa', 'g-jawa'),
       ('Bali dan Nusa Tenggara', 'Sukasada menjadi satu-satunya kecamatan Awas di Bali, sedangkan Nusa Tenggara {{sorot:memerlukan data lapangan BPBD}} sebelum prioritas ditetapkan', 'g-balinusra'),
       ('Kalimantan', f'Kalimantan Barat memiliki {t_kb} kab/kota berlevel Awas, ditambah {{{{sorot:banjir yang belum surut}}}} di Sambas dan Kapuas', 'g-kalimantan'),
       ('Sulawesi', 'Kecamatan Awas di Maros dan Makassar mencakup {{sorot:Bandara Sultan Hasanuddin dan kawasan Malino}} yang ramai selama Nataru', 'g-sulawesi'),
       ('Maluku dan Papua', 'Wilayah Maluku dan Papua yang bergantung pada kapal dan pesawat {{sorot:memerlukan cadangan logistik}} sebelum Natal tiba', 'g-malpap')]
for nama, judul, g in WIL:
    slide.append((tv if nama == 'Sumatra' else bebas)(f'Wilayah {nama}', judul, 'BMKG, Desember 2026; laporan harian BNPB, 5 Desember 2026; DIBI BNPB',
                       KET_LV + ' ' + KET_IRBI + ' ' + V + ' Huntara adalah hunian pascabencana sebelum hunian tetap.', g, 'tabel'))
slide.append(bebas('Jalur perjalanan dan penyeberangan',
                   'Bandara Makassar dan Padang berada di wilayah dengan {{sorot:peringatan hujan tertinggi}} selama bulan Desember',
                   'BMKG, Desember 2026; Kementerian Perhubungan, 25 November 2026',
                   'Kepadatan penyeberangan Merak ke Bakauheni dan Ketapang ke Gilimanuk menurut Kementerian Perhubungan menunjukkan keterpaparan kegiatan '
                   'dan tidak menunjukkan peluang bencana. ASDP adalah PT ASDP Indonesia Ferry. ' + V,
                   'g-simpul', 'tabel'))
slide.append(bebas('Peribadatan dan destinasi wisata',
                   'Dua belas destinasi wisata pegunungan dan pantai berada di kecamatan Awas, sehingga {{sorot:pengelola perlu bertindak sebelum libur}}',
                   S_BMKG,
                   KET_LV + ' Jenis bahaya adalah potensi umum kawasan dan perlu dikuatkan rekomendasi teknis instansi terkait.',
                   'g-wisata', 'panel'))

# bab 3
slide.append(bebas('Pekerjaan antisipasi sebelum Nataru',
                   'Penetapan status dan distribusi logistik {{sorot:sudah berjalan}}, sedangkan lima pekerjaan lain dipastikan lewat laporan BPBD per lokasi',
                   'Laporan harian BNPB, 5 Desember 2026; data logistik BNPB, 29 November 2026',
                   'Status per pekerjaan memakai kategori pada kolom Status. ' + V + ' ' + KET_PB,
                   'g-kerja', 'tabel', 'deskriptif'))
slide.append(bebas('Stok penyangga gudang BNPB',
                   'Stok penyangga di gudang Jatiasih dan UPT Sumatera Barat {{sorot:siap dikirim}} bila daerah membutuhkan tambahan logistik dan peralatan',
                   'BNPB, buffer stock gudang Jatiasih dan UPT Sumatera Barat, 29 November 2026',
                   'Hanya barang berkondisi baik. Angka Jatiasih menggabungkan stok gudang dengan barang pengadaan 2026 yang belum didistribusikan. UPT adalah Unit Pelaksana Teknis.',
                   'g-stok', 'panel', 'deskriptif'))
_l1 = bebas('Bantuan logistik dan peralatan per provinsi, Sumatra sampai Nusa Tenggara',
            'Setiap BPBD provinsi dan kab/kota menerima logistik dan peralatan, dengan pengiriman ke wilayah barat {{sorot:tuntas pertengahan Desember}}',
            'BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026',
            'Pada kolom BPBD, angka pertama adalah BPBD provinsi dan angka kedua adalah jumlah BPBD kab/kota penerima. DKI Jakarta hanya tingkat provinsi karena kota administrasi belum memiliki BPBD. Jumlah per kab/kota mengikuti kelas Indeks Risiko Bencana Indonesia (IRBI).',
            'g-lprov1', 'tabel', 'deskriptif')
_l2 = bebas('Bantuan logistik dan peralatan per provinsi, Kalimantan sampai Papua',
            'Pengiriman ke Kalimantan, Sulawesi, Maluku, dan Papua {{sorot:dimulai lebih awal}} karena jarak tempuhnya lebih jauh',
            'BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026',
            'Baris terakhir adalah total seluruh provinsi. Total distribusi lebih kecil dari jumlah pengadaan karena sebagian barang menjadi stok penyangga di gudang BNPB.',
            'g-lprov2', 'tabel', 'deskriptif')
_l1['seri'] = _l2['seri'] = 'lprov'
slide += [_l1, _l2]
slide.append(tv('Skenario respons dan pemicu tindakan',
                   'Empat skenario respons memakai satu alur kerja, dengan {{sorot:rute cadangan}} bila saluran utama gagal',
                   'BNPB, panduan paparan Rakor Nataru, 30 November 2026',
                   'Pemicu tindakan mengikuti rencana kontinjensi dan rekomendasi teknis setempat. Keputusan operasi transportasi berada pada otoritas terkait.',
                   'g-skenario', 'panel', 'deskriptif'))
slide.append(bebas('Hubungan posko dan informasi kepada masyarakat',
                   'Posko daerah menjadi {{sorot:penghubung tunggal}} antara warga, BNPB, transportasi, pengamanan, SAR, dan layanan dasar',
                   'BNPB, November 2026',
                   'Setiap instansi tetap menjalankan kewenangannya. Korlantas adalah Korps Lalu Lintas Polri. SAR adalah pencarian dan pertolongan. ' + KET_PB,
                   'g-posko', 'panel', 'deskriptif'))

# bab 4
slide.append(tv('Keputusan dan tindak lanjut Rakor',
                   'Enam usulan keputusan untuk disepakati agar {{sorot:pekerjaan antisipasi tuntas}} sebelum perjalanan Natal dimulai',
                   'BNPB, usulan untuk Rakor Angkutan Nataru, 6 Desember 2026',
                   'Tenggat adalah usulan untuk disepakati dan dapat disesuaikan dengan keputusan Rakor serta kewenangan tiap instansi.',
                   'g-keputusan', 'tabel', 'deskriptif'))
# lampiran: lembar data per lokasi (guideline: satu lembar data per lokasi, delapan unsur)
NAMA_LB = ['Aceh Singkil dan Kota Subulussalam', 'Tapanuli Tengah dan Mandailing Natal', 'Kota Padang dan Padang Pariaman', 'Rokan Hilir',
           'Palembang, Banyuasin, Ogan Ilir', 'Koridor Puncak, Kab. Bogor', 'Sukabumi dan Cianjur selatan', 'Dieng, Wonosobo dan Banjarnegara',
           'Cilacap dan Banyumas', 'Batu, Pacet, Prigen', 'Sukasada, Kab. Buleleng', 'Kapuas Hulu', 'Banjar dan Banjarbaru',
           'Maros, Pangkep, Makassar', 'Kepulauan Sangihe', 'Merak, Bakauheni, Ketapang, Gilimanuk', 'Kaimana dan Fakfak']
TAJUK = ['Aceh Singkil', 'Tapanuli Tengah', 'Kota Padang', 'Rokan Hilir', 'Palembang', 'koridor Puncak', 'Sukabumi selatan', 'Dieng',
         'Cilacap', 'Kota Batu', 'Sukasada', 'Kapuas Hulu', 'Banjarbaru', 'Maros dan Makassar', 'Kepulauan Sangihe', 'pelabuhan penyeberangan', 'Kaimana']
for _i, _nm in enumerate(NAMA_LB, 1):
    _x = bebas(f'Lampiran lembar data {_i}', f'Lampiran data lokasi {TAJUK[_i - 1]}: bahaya, keterpaparan, kapasitas, dan usulan tindakan',
               'BMKG, Desember 2026; laporan harian BNPB, 29 November 2026; InaRISK BNPB; DIBI BNPB',
               'Unsur perlindungan warga dan kondisi lapangan dilengkapi BPBD. ' + KET_IRBI, f'g-lb{_i:02d}', 'panel', 'deskriptif')
    _x['seri'] = 'lampiran'
    slide.append(_x)
slide.append({'jenis': 'penutup', 'foto': 'foto/kembang-api-bundaran-hi.jpg', 'kredit': KR_TAMIANG,
              'laporan': 'Antisipasi dan kesiapan penanganan bencana selama Nataru 2026/2027, paparan Kepala BNPB dalam Rakor Persiapan Angkutan Nataru'})

(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')

spek = {
    '_catatan': 'Dibangun dari spek/bangun_spek.py.',
    'arah': 'Guideline Rakor Nataru 30 Nov 2026 (18 slide); standar paparan Hidromet Basah 301126; isi hanya data sistem, sisanya perlu verifikasi.',
    'pesan_kunci': 'Nataru 2026/2027 jatuh pada puncak musim hujan; lokasi prioritas, pekerjaan antisipasi, dan pengampunya perlu disepakati.',
    'judul_dokumen': 'Antisipasi dan Kesiapan Penanganan Bencana Selama Nataru 2026/2027',
    'subjek_dokumen': 'Paparan Kepala BNPB dalam Rakor Persiapan Penyelenggaraan Angkutan Natal 2026 dan Tahun Baru 2027',
    'basi_boleh': {'lalu.*': 'periode Nataru lalu sebagai pembanding, dikutip sebagai rujukan'},
    'tanpa_alur': 'usulan keputusan ditampilkan sebagai tabel diagram (pola paparan 301126)',
    'format': 'kajian', 'kajian': 'nataru', 'tanggal': '2026-12-07', 'cut_off': '6 Des 2026',
    'bagian': [{'judul': 'Kondisi dan Periode Nataru', 'label': 'Kondisi'},
               {'judul': 'Lokasi Prioritas per Wilayah', 'label': 'Lokasi Prioritas'},
               {'judul': 'Kesiapan dan Skenario Respons', 'label': 'Kesiapan'},
               {'judul': 'Usulan Keputusan', 'label': 'Keputusan'}],
    'slide': slide}
_bag_seri = {0: 'kris', 1: 'kondisi', 2: 'lokasi', 3: 'kesiapan', 4: 'keputusan', 5: 'lampiran'}
_awal = [('KRIS', 0), ('Ringkasan', 1), ('Wilayah Sumatra', 2), ('Pekerjaan antisipasi', 3), ('Keputusan dan tindak lanjut', 4), ('Lampiran lembar data', 5)]
_bag = 1
for _x in slide:
    _p = _x.get('pesan') or ''
    for _pre, _k in _awal:
        if _p.startswith(_pre):
            _bag = _k
    if _x.get('jenis') not in ('sampul', 'daftar-isi', 'penutup') and not _x.get('seri'):
        _x['seri'] = _bag_seri[_bag]
_awal_bab = {1: 'Ringkasan', 2: 'Wilayah Sumatra', 3: 'Pekerjaan antisipasi', 4: 'Keputusan dan tindak lanjut'}
for _k in sorted(_awal_bab, reverse=True):
    _ix = next(n for n, x in enumerate(spek['slide']) if (x.get('pesan') or '').startswith(_awal_bab[_k]))
    spek['slide'].insert(_ix, {'jenis': 'pembatas-seksi', 'bagian': _k})
spek['slide'] = [x for x in spek['slide'] if not (x.get('pesan') or '').startswith('Lampiran lembar data')]
_kr = next(x for x in spek['slide'] if (x.get('pesan') or '').startswith('KRIS'))
spek['slide'].remove(_kr)
_kr['seri'] = 'kris'
_ip = next(n for n, x in enumerate(spek['slide']) if x['jenis'] == 'penutup')
spek['slide'].insert(_ip, _kr)
(AKAR / 'spek' / 'nataru-angkutan-071226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek ditulis,', len(spek['slide']), 'halaman')
for n, x in enumerate(spek['slide'], 1):
    print(n, x['jenis'], (x.get('pesan') or '')[:50])


# ---------------------------------------------------------------- versi singkat sesi diskusi (guideline: ringkasan, peta, wilayah
# yang paling memerlukan keputusan, kesiapan dukungan, usulan tindak lanjut); rincian lain tetap di deck lengkap
import copy
PILIH = ['Ringkasan', 'Peta nasional', 'Wilayah Sumatra', 'Wilayah Jawa', 'Stok penyangga', 'Keputusan dan tindak lanjut']
sl = [copy.deepcopy(x) for x in spek['slide'] if x['jenis'] in ('sampul', 'daftar-isi', 'pembatas-seksi', 'penutup') or any((x.get('pesan') or '').startswith(k) for k in PILIH)]
for x in sl:
    pass
    if (x.get('pesan') or '').startswith('Ringkasan'):
        x['modul'][0]['foto'][0]['berkas'] = 'foto/g-ringkas-s.png'
        x['keterangan'] = 'Rincian setiap temuan tersedia di deck lengkap. Nataru adalah Natal dan Tahun Baru. ' + KET_PB
sl = [x for x in sl if not (x.get('jenis') == 'pembatas-seksi' and x.get('bagian') == 5)]
sl = [x for x in sl if not (x.get('pesan') or '').startswith('Lampiran')]
sing = dict(spek, slide=sl, tanpa_alur='versi singkat sesi diskusi; rincian di deck lengkap', bagian=spek['bagian'])
kredit['foto/g-ringkas-s.png'] = GB
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')
(AKAR / 'spek' / 'nataru-angkutan-singkat-071226.json').write_text(json.dumps(sing, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek singkat,', len(sl), 'halaman')
