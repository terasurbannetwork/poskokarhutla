"""Spek paparan Kepala BNPB, Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah, Kemendagri, 30 Nov 2026.

Dibuat baru (pemilik 29 Nov 2026: "buat baru tanpa terpengaruh" deck Antigravity). Arah dari pemilik dan Bang Ghozi:
- penekanan rapat = ARAHAN Kepala BNPB kepada kepala daerah, berbasis SE Kepala BNPB Nomor 4 Tahun 2026, dengan tindak
  lanjut konkret (penetapan status siaga darurat agar dukungan pusat bisa langsung masuk);
- jelaskan mekanisme penetapan status dan beda siaga dengan tanggap darurat, serta dukungan yang bisa diminta pada
  masing-masing; siaga darurat = jembatan kesiapsiagaan ke tanggap darurat;
- data kegiatan BNPB pelengkap; per kedeputian paling banyak 3 slide, dalam satu alur, tanpa menyebut nama deputi;
- nama perusahaan operator OMC dihilangkan; masukkan slide KRIS dan rope analogy (dari deck Sespimti 19 Nov 2026);
- ambil juga data dari sistem kita (DIBI, prakiraan, status darurat).
Bahan: PDF Kesiapsiagaan Hidromet Basah (29 Nov), PPT Deputi 2 TA 2026, Buffer Stock dan Daftar Penerima Bantuan (Logpal,
29 Nov), update OMC 28 Nov; DIBI BNPB lewat repo (public/data/dibi_kejadian.json, data/kajian-bnpb/data/dibi), JDIH BNPB
(data/hukum/seed.sql: Perban 4/2020, Perpres 17/2018 jo. 46/2026).
"""
import csv, json, collections
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
REPO = Path('D:/Project/Work/BNPB/poskokarhutla')
D = AKAR / 'data' / 'hb'
D.mkdir(parents=True, exist_ok=True)


def tulis_csv(nama, kolom, baris):
    with open(D / nama, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(kolom)
        w.writerows(baris)
    return f'data/hb/{nama}'


# ---------- tema ----------
tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['hidromet'] = {
    'judul': 'Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah',
    'subjudul': 'Arahan dan Langkah Kesiapsiagaan Menghadapi Puncak Musim Hujan 2026/2027',
    'judul_pendek': 'Kesiapsiagaan Hidrometeorologi Basah',
    'nama_berkas': 'Paparan Kepala BNPB Kesiapsiagaan Hidromet Basah {DDMMYY}',
    'batas_halaman_isi': None, 'lampiran': 'ABCDEFGHIJKL',
    'kata_kunci': ['BNPB', 'hidrometeorologi basah', 'siaga darurat', 'kesiapsiagaan', 'kepala daerah', 'Kemendagri'],
    'cakupan_sampul': 'gubernur dan bupati/wali kota se-Indonesia'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_TAMIANG = 'Foto: BNPB, banjir Aceh Tamiang 6 Desember 2025, domain publik, Wikimedia Commons'
KR_TAPTENG = 'Foto: BNPB, Kepala BNPB meninjau sabo dam di Tapanuli Tengah, 17 November 2026'
KR_KABAN = 'Foto: Komunikasi Kebencanaan BNPB, Ratna Riadhini Darmawan, Medan, 16 November 2026'
KR_KRIS = 'Foto: BNPB, rapat koordinasi lintas lembaga di Jawa Timur, 23 Oktober 2026'
KR_OMC = 'Foto: BNPB, Operasi Modifikasi Cuaca di Aceh Besar, 26 November 2026'
KR_BMKG = 'Peta: BMKG, Peringatan Dini Curah Hujan Tinggi Dasarian III November 2026'
KR_SIRENE = 'Peta: BNPB, sebaran sirene peringatan dini yang telah dihibahkan ke BPBD, 2025'
KR_SOP = 'Foto: BNPB, rapat koordinasi SOP peringatan dan aksi dini bersama Kementerian PU dan BMKG, November 2026'
(AKAR / 'kredit.json').write_text(json.dumps({
    'foto/banjir-aceh-tamiang.jpg': KR_TAMIANG, 'foto/kris-rakor-jatim.jpg': KR_KRIS, 'foto/omc-pksnk-261126.jpg': KR_OMC,
    'foto/bmkg-pd-dasarian3-nov.jpg': KR_BMKG, 'foto/omc-posko-281126.jpg': 'Foto: BNPB, pemuatan bahan semai di Posko Bandara Sultan Iskandar Muda, 28 November 2026', 'foto/peta-sirene.jpg': KR_SIRENE, 'foto/rakor-sop-peringatan.jpg': KR_SOP,
    'foto/g-kris.png': 'Grafis: BNPB, prinsip kerja KRIS', 'foto/g-status.png': 'Grafis: BNPB', 'foto/g-mekanisme.png': 'Grafis: BNPB', 'foto/g-dukungan.png': 'Grafis: BNPB', 'foto/g-peran.png': 'Grafis: BNPB', 'foto/g-omcfoto.png': KR_OMC, 'foto/g-pulsum.png': 'Grafis: BNPB', 'foto/g-pulalur.png': 'Grafis: BNPB', 'foto/g-hibah.png': 'Grafis: BNPB', 'foto/g-stok.png': 'Grafis: BNPB', 'foto/g-lprov1.png': 'Grafis: BNPB', 'foto/g-lprov2.png': 'Grafis: BNPB', 'foto/g-pesan.png': 'Foto latar: Kompas.com, banjir di Sumatra, 28 November 2025', 'foto/g-sirene.png': 'Grafis: BNPB', 'foto/g-omc.png': 'Grafis: BNPB', 'foto/g-distribusi.png': 'Grafis: BNPB', 'foto/banjir-aceh-tamiang-potong.jpg': KR_TAMIANG, 'foto/g-ringkas.png': 'Grafis: BNPB', 'foto/g-peta.png': 'Grafis: BNPB', 'foto/g-bmkg.png': 'Grafis: BNPB', 'foto/g-bulan.png': 'Grafis: BNPB', 'foto/g-matriks.png': 'Grafis: BNPB', 'foto/g-arahan.png': 'Grafis: BNPB', 'foto/g-komando.png': 'Grafis: BNPB', 'foto/g-logistik.png': 'Grafis: BNPB', 'foto/kepala-rakor-medan.jpg': KR_KABAN, 'foto/kristomei-tapteng.jpg': KR_TAPTENG, 'foto/rakor-sop-sda.jpg': KR_SOP}, ensure_ascii=False, indent=1), encoding='utf-8')


# ---------- pustaka ----------
def pus(id_, penulis, singkat, tahun, judul, url):
    return {'id': id_, 'type': 'dataset', 'author': [{'literal': penulis, 'singkatan': singkat}], 'issued': {'date-parts': [[tahun]]},
            'title': judul, 'URL': url, 'verifikasi': 'primer', 'note': ''}


BNPB = 'Badan Nasional Penanggulangan Bencana'
PUS = [pus('dibi', BNPB, 'BNPB', 2026, 'Data dan Informasi Bencana Indonesia', 'https://dibi.bnpb.go.id/'),
       pus('infografis', BNPB, 'BNPB', 2026, 'Infografis Bencana Indonesia 2026, pemutakhiran 28 November 2026', 'https://bnpb.go.id/infografis'),
       pus('bmkg-musim', 'Badan Meteorologi, Klimatologi, dan Geofisika', 'BMKG', 2026, 'Prediksi Musim Hujan 2026/2027 di Indonesia',
           'https://www.bmkg.go.id/iklim/prediksi-musim-hujan-2026-2027-di-indonesia'),
       pus('bmkg-pd', 'Badan Meteorologi, Klimatologi, dan Geofisika', 'BMKG', 2026,
           'Peringatan Dini Curah Hujan Tinggi Dasarian III November 2026', 'https://www.bmkg.go.id/iklim/peringatan-dini-curah-hujan'),
       pus('pusdalops', BNPB, 'BNPB', 2026, 'Peta sebaran status siaga darurat bencana hidrometeorologi basah, Pusdalops BNPB', 'https://bnpb.go.id/'),
       pus('perban-4-2020', BNPB, 'BNPB', 2020, 'Peraturan BNPB Nomor 4 Tahun 2020 tentang Penggunaan Dana Siap Pakai',
           'https://jdih.bnpb.go.id/dokumen/Peraturan/perban-nomor-4-tahun-2020'),
       pus('perpres-17-2018', 'Pemerintah Republik Indonesia', 'Perpres', 2018,
           'Peraturan Presiden Nomor 17 Tahun 2018 tentang Penyelenggaraan Penanggulangan Bencana dalam Keadaan Tertentu',
           'https://jdih.bnpb.go.id/dokumen/Peraturan/perpres-nomor-17-tahun-2018'),
       pus('kegiatan', BNPB, 'BNPB', 2026, 'Bahan kegiatan pencegahan, penanganan darurat, logistik dan peralatan BNPB, 29 November 2026', 'https://bnpb.go.id/'),
       pus('omc', BNPB, 'BNPB', 2026, 'Laporan pelaksanaan Operasi Modifikasi Cuaca dan prospek BMKG, 28 November 2026', 'https://bnpb.go.id/')]
(AKAR / 'pustaka.json').write_text(json.dumps(PUS, ensure_ascii=False, indent=1), encoding='utf-8')

ANGKA = {}


def A(kunci, nilai, satuan, pustaka, sumber, tanggal=None, keyakinan='resmi'):
    e = {'nilai': nilai, 'satuan': satuan, 'pustaka': pustaka, 'sumber': sumber, 'keyakinan': keyakinan}
    if tanggal:
        e['tanggal_data'] = tanggal
    ANGKA[kunci] = e
    return '{{angka:%s}}' % kunci


S_INF = 'BNPB, Infografis Bencana Indonesia 2026, 28 November 2026'
S_DIBI = 'DIBI BNPB, Desember 2025 sampai 23 November 2026'
S_BMKG = 'BMKG, Peringatan Dini Curah Hujan Tinggi Dasarian III November 2026; BMKG, Prediksi Musim Hujan 2026/2027'
S_PUSD = 'Pusdalops BNPB, status siaga darurat bencana hidrometeorologi basah, 29 November 2026'
S_DSP = 'Peraturan BNPB Nomor 4 Tahun 2020 tentang Penggunaan Dana Siap Pakai'
S_KEG = 'BNPB, bahan kegiatan kesiapsiagaan hidrometeorologi basah, 29 November 2026'
S_LOG = 'Data logistik BNPB, 29 November 2026'
S_OMC = 'BNPB, laporan pelaksanaan OMC dan prospek BMKG, 28 November 2026'

# ---------- DIBI: kejadian hidrometeorologi basah per bulan ----------
dk = json.loads((REPO / 'public/data/dibi_kejadian.json').read_text(encoding='utf-8'))
BASAH = ('Banjir', 'Longsor', 'Cuaca', 'Gelombang', 'Angin', 'Gerakan Tanah')
bln = collections.Counter()
for x in dk['kejadian']:
    if x.get('bencana', 1) != 0 and any(s in x['jenis'] for s in BASAH):
        bln[x['tanggal'][:7]] += x.get('kejadian', 1)
NB = 'Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des'.split()
deret = [[f'{NB[m - 1]} {str(y)[2:]}', bln.get(f'{y}-{m:02d}', 0)] for y, m in [(2025, 12)] + [(2026, i) for i in range(1, 12)]]
deret[-1][0] = 'Nov 26*'
tulis_csv('bulan_basah.csv', ['bulan', 'kejadian'], deret)
t_des = A('dibi.des25', bln['2025-12'], 'kejadian', 'dibi', 'DIBI BNPB, Desember 2025', '2025-12-31')
t_agu = A('dibi.agu26', bln['2026-08'], 'kejadian', 'dibi', 'DIBI BNPB, Agustus 2026', '2026-08-31')
print('bulanan', deret)

tulis_csv('inf_2026.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Banjir', 703, 'banjir', 'kejadian banjir'],
    ['Cuaca ekstrem', 410, 'cuaca-ekstrem', 'kejadian cuaca ekstrem'],
    ['Tanah longsor', 126, 'longsor', 'kejadian tanah longsor'],
    ['Meninggal dunia', 452, 'jiwa', 'jiwa meninggal dunia, semua bencana'],
    ['Menderita dan mengungsi', 6289951, 'pengungsi', 'jiwa menderita dan mengungsi'],
    ['Rumah rusak berat', 32893, 'rumah', 'unit rumah rusak berat']])
t_total = A('inf.total', 2498, 'kejadian', 'infografis', S_INF, '2026-11-28')
t_inf_basah = A('inf.basah', 703 + 410 + 126 + 14, 'kejadian', 'infografis', S_INF, '2026-11-28')
t_inf_basah_p = A('inf.basah_persen', round(100 * (703 + 410 + 126 + 14) / 2498, 1), 'persen', 'infografis', S_INF, '2026-11-28')
INF_PROV = {'Aceh': 119, 'Sumatera Utara': 129, 'Sumatera Barat': 30, 'Riau': 64, 'Jambi': 11, 'Sumatera Selatan': 50, 'Bengkulu': 16,
            'Lampung': 64, 'Kep. Bangka Belitung': 42, 'Kepulauan Riau': 20, 'DKI Jakarta': 20, 'Jawa Barat': 261, 'Jawa Tengah': 414,
            'DI Yogyakarta': 14, 'Jawa Timur': 301, 'Banten': 48, 'Bali': 13, 'Nusa Tenggara Barat': 73, 'Nusa Tenggara Timur': 30,
            'Kalimantan Barat': 42, 'Kalimantan Tengah': 68, 'Kalimantan Selatan': 47, 'Kalimantan Timur': 68, 'Kalimantan Utara': 33,
            'Sulawesi Utara': 49, 'Sulawesi Tengah': 119, 'Sulawesi Selatan': 168, 'Sulawesi Tenggara': 34, 'Gorontalo': 12,
            'Sulawesi Barat': 28, 'Maluku': 28, 'Maluku Utara': 33, 'Papua': 3, 'Papua Barat': 8, 'Papua Selatan': 4,
            'Papua Tengah': 4, 'Papua Pegunungan': 7, 'Papua Barat Daya': 24}
assert sum(INF_PROV.values()) == 2498, sum(INF_PROV.values())
tulis_csv('peta_inf.csv', ['provinsi', 'kejadian'], sorted(INF_PROV.items(), key=lambda r: -r[1]))
t_jawa3 = A('inf.jawa3_persen', round(100 * (414 + 301 + 261) / 2498, 1), 'persen', 'infografis', S_INF, '2026-11-28')
tulis_csv('inf_jenis.csv', ['judul', 'isi', 'ikon', 'nilai'], [
    ['Banjir', 'Terbanyak tahun ini.', 'banjir', 703],
    ['Cuaca ekstrem', 'Hujan lebat dan angin.', 'cuaca-ekstrem', 410],
    ['Tanah longsor', 'Daerah perbukitan.', 'longsor', 126],
    ['Gelombang', 'Pasang dan abrasi.', 'gelombang-abrasi', 14],
    ['Lainnya', 'Karhutla, kekeringan, geologi.', 'karhutla', 2498 - (703 + 410 + 126 + 14)]])
tulis_csv('inf_dampak.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Meninggal dunia', 452, 'jiwa', 'jiwa meninggal dunia'],
    ['Hilang', 37, 'jiwa', 'jiwa hilang'],
    ['Luka-luka', 3306, 'kesehatan', 'jiwa luka-luka'],
    ['Menderita dan mengungsi', 6289951, 'pengungsi', 'jiwa menderita dan mengungsi'],
    ['Rumah rusak berat', 32893, 'rumah', 'unit rumah rusak berat'],
    ['Satuan pendidikan rusak', 2428, 'sekolah', 'unit satuan pendidikan rusak']])
t_hidro = A('inf.hidro_persen', 99.27, 'persen', 'infografis', S_INF, '2026-11-28')

# ---------- pelajaran Sumatra akhir 2025 ----------
S_SUM = 'DIBI BNPB, banjir dan longsor Aceh, Sumatera Utara, dan Sumatera Barat, 22 November sampai 31 Desember 2025'
tulis_csv('sumatra25.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Meninggal dunia', 1202, 'jiwa', 'jiwa meninggal dunia'],
    ['Hilang', 140, 'jiwa', 'jiwa hilang'],
    ['Mengungsi', 970876, 'pengungsi', 'jiwa mengungsi'],
    ['Rumah rusak berat', 62956, 'rumah', 'unit rumah rusak berat']])
t_sum_prov = A('sum.prov', 3, 'provinsi', 'dibi', S_SUM, '2025-12-31')

# ---------- BMKG ----------
t_awas = A('bmkg.awas_kab', 2, 'kabupaten', 'bmkg-pd', 'BMKG, Peringatan Dini Curah Hujan Tinggi Dasarian III November 2026', '2026-11-20')
t_siaga_prov = A('bmkg.siaga_prov', 8, 'provinsi', 'bmkg-pd', 'BMKG, Peringatan Dini Curah Hujan Tinggi Dasarian III November 2026', '2026-11-20')
t_zom_puncak = A('bmkg.zom_puncak_des', 155, 'ZOM', 'bmkg-musim', 'BMKG, Prediksi Musim Hujan 2026/2027', '2026-10-02')
t_zom_mundur = A('bmkg.zom_mundur', 529, 'ZOM', 'bmkg-musim', 'BMKG, Prediksi Musim Hujan 2026/2027', '2026-10-02')
t_zom_mundur_p = A('bmkg.zom_mundur_persen', 61.1, 'persen luas daratan', 'bmkg-musim', 'BMKG, Prediksi Musim Hujan 2026/2027', '2026-10-02')

# ---------- status siaga darurat (Pusdalops) ----------
SIAGA = [['Aceh', 'Aceh Tenggara, Gayo Lues, Aceh Tengah, Bener Meriah', 4],
         ['Sumatera Utara', 'Kota Gunungsitoli', 1],
         ['Sumatera Barat', 'Agam, Padang Pariaman, Kota Padang', 3],
         ['Riau', 'Kota Dumai, Rokan Hilir', 2],
         ['Lampung', 'Status tingkat provinsi', ''],
         ['Jawa Barat', 'Kota Bogor, Kota Tasikmalaya', 2],
         ['Jawa Timur', 'Lumajang', 1],
         ['Nusa Tenggara Timur', 'Nagekeo', 1],
         ['Kalimantan Barat', 'Melawi', 1],
         ['Kalimantan Utara', 'Kota Tarakan, Bulungan', 2],
         ['Kalimantan Timur', 'Kutai Barat, Kutai Timur, Berau', 3]]
tulis_csv('siaga.csv', ['provinsi', 'wilayah', 'jumlah'], SIAGA)
n_kab = sum(r[2] or 0 for r in SIAGA)
t_siaga_kab = A('pusd.siaga_kab', 21, 'kabupaten/kota', 'pusdalops', S_PUSD, '2026-11-29')
t_siaga_prv = A('pusd.siaga_prov', 5, 'provinsi', 'pusdalops', S_PUSD, '2026-11-29')
t_siaga_sebar = A('pusd.siaga_sebar', len(SIAGA), 'provinsi', 'pusdalops', S_PUSD, '2026-11-29')
tulis_csv('status_ringkas.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Siaga darurat', 21, 'peringatan', 'kabupaten/kota berstatus siaga darurat'],
    ['Provinsi', 5, 'wilayah', 'provinsi berstatus siaga darurat'],
    ['Peringatan Siaga BMKG', 8, 'cuaca-ekstrem', 'provinsi dengan peringatan Siaga hujan BMKG'],
    ['Peringatan Awas BMKG', 2, 'banjir', 'kabupaten dengan peringatan Awas hujan BMKG']])

# ---------- Dana Siap Pakai ----------
t_lapor = A('dsp.lapor_hari', 3, 'hari', 'perban-4-2020', 'Peraturan BNPB Nomor 4 Tahun 2020, Pasal 4', '2020-05-15')
t_dok = A('dsp.dokumen', 6, 'dokumen', 'perban-4-2020', 'Peraturan BNPB Nomor 4 Tahun 2020, Pasal 4', '2020-05-15')

# ---------- peringatan dini dan kesiapsiagaan ----------
tulis_csv('sirene.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Sirene', 99, 'peringatan', 'sirene peringatan dini terpasang'],
    ['Kabupaten/kota', 47, 'wilayah', 'kabupaten/kota yang memiliki sirene'],
    ['Banjir', 25, 'banjir', 'lokasi sirene peringatan banjir'],
    ['Provinsi', 15, 'lembaga', 'provinsi penerima sirene']])
A('keg.sirene_kab', 47, 'kabupaten/kota', 'kegiatan', S_KEG, '2026-11-29')
t_renkon = A('keg.renkon_kab', 7, 'kabupaten/kota', 'kegiatan', S_KEG, '2026-11-29')
t_destana = A('keg.destana', 10, 'desa/kelurahan', 'kegiatan', S_KEG, '2026-11-29')
t_uld = A('keg.uld', 58, 'unit', 'kegiatan', S_KEG, '2026-11-29')

# ---------- OMC ----------
tulis_csv('omc.csv', ['label', 'nilai', 'satuan', 'ket', 'ikon'], [
    ['Sorti', 23, 'sorti', 'sorti penerbangan semai awan di Aceh', 'kalender'],
    ['Bahan semai', 20.4, 'ton', 'bahan semai garam dan kapur tohor', 'cuaca-ekstrem'],
    ['Curah hujan harian', 26.97, 'persen', 'penurunan rata-rata curah hujan harian', 'turun'],
    ['Kejadian bencana', 50.91, 'persen', 'penurunan kejadian bencana dibanding sebelum operasi', 'turun']])
t_omc_a = A('omc.kej_awal', 55, 'kejadian', 'omc', S_OMC, '2026-11-28')
t_omc_b = A('omc.kej_akhir', 27, 'kejadian', 'omc', S_OMC, '2026-11-28')

# ---------- logistik dan peralatan ----------
tulis_csv('peralatan.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Mobil rescue', 56, 'ambulans', 'unit mobil rescue'],
    ['Truk tangki air', 105, 'truk', 'unit truk tangki air bersih'],
    ['Perahu', 75, 'perahu', 'unit perahu beserta mesin'],
    ['Tenda pengungsi', 360, 'pengungsi', 'set tenda pengungsi'],
    ['Tenda keluarga', 500, 'pengungsi', 'set tenda keluarga'],
    ['Dapur umum', 40, 'dapur-umum', 'unit mobil dapur umum']])
tulis_csv('logistik.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Makanan siap saji', 55000, 'makanan', 'paket makanan siap saji'],
    ['Selimut', 65000, 'selimut', 'paket selimut'],
    ['Matras', 65000, 'matras', 'lembar matras'],
    ['Terpal', 45000, 'terpal', 'lembar terpal']])

REG = [['Papua', 'reg.papua', 10, 6, 38, 2, 40, 4, 6, 5840, 5080],
       ['Maluku', 'reg.maluku', 11, 2, 17, 4, 28, 1, 4, 2760, 2380],
       ['Sulawesi', 'reg.sulawesi', 12, 6, 70, 11, 56, 9, 13, 9080, 8020],
       ['Kalimantan', 'reg.kalimantan', 13, 5, 47, 12, 24, 11, 1, 5320, 5300],
       ['Bali Nusa Tenggara', 'reg.balinusra', 14, 3, 37, 4, 32, 9, 3, 4680, 4220],
       ['Sumatera', 'reg.sumatera', 15, 10, 119, 35, 104, 25, 8, 16240, 15120],
       ['Jawa', 'reg.jawa', 16, 5, 82, 28, 48, 14, 16, 10480, 10180]]
tulis_csv('distribusi.csv', ['regional', 'tanggal', 'prov', 'kabkota', 'tenda', 'perahu', 'rescue', 'selimut', 'mss'],
          [[r[0], f'{r[2]} Desember', r[3], r[4] + r[5], r[6], r[7], r[8], r[9], r[10]] for r in REG])
n_kk = sum(r[4] + r[5] for r in REG)
t_kk = A('dist.kabkota', 504, 'kabupaten/kota', 'kegiatan', S_LOG, '2026-11-29')
tulis_csv('buffer.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Tenda pengungsi', 202, 'pengungsi', 'set tenda pengungsi kondisi baik'],
    ['Matras', 53040, 'matras', 'lembar matras'],
    ['Selimut', 34560, 'selimut', 'lembar selimut'],
    ['Makanan siap saji', 22500, 'makanan', 'paket makanan siap saji']])
print('kab/kota penerima logistik', n_kk, 'siaga kab', n_kab)

(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')


# ---------- data per provinsi (peta, matriks, lampiran) ----------
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts' / 'visual'))
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from peta import PROV  # nama provinsi baku modul peta
KODE_P = {v: k for k, v in PROV.items()}
S_DIBI26 = 'DIBI BNPB, 1 Januari sampai 23 November 2026'
S_INA = 'InaRISK BNPB, jiwa terpapar dan Indeks Kapasitas Daerah'
d26 = collections.defaultdict(collections.Counter)
SINGKAT_K = {'Jawa Barat': 'Jabar', 'Jawa Tengah': 'Jateng', 'Jawa Timur': 'Jatim', 'Sumatera Utara': 'Sumut', 'Nusa Tenggara Barat': 'NTB', 'Sulawesi Selatan': 'Sulsel', 'Sulawesi Tengah': 'Sulteng', 'Sumatera Selatan': 'Sumsel', 'Sumatera Barat': 'Sumbar', 'Kalimantan Selatan': 'Kalsel', 'Kalimantan Barat': 'Kalbar', 'Nusa Tenggara Timur': 'NTT'}
NAMA_DIBI = {'Kepulauan Bangka Belitung': 'Kep. Bangka Belitung', 'Daerah Istimewa Yogyakarta': 'DI Yogyakarta', 'DIY': 'DI Yogyakarta'}
for x in dk['kejadian']:
    if x['tanggal'] >= '2026-01-01' and x.get('bencana', 1) != 0 and any(s_ in x['jenis'] for s_ in BASAH):
        c = d26[KODE_P.get(NAMA_DIBI.get(x['prov'], x['prov']), x['prov_kode'])]
        c['n'] += x.get('kejadian', 1); c['mh'] += x.get('meninggal', 0) + x.get('hilang', 0); c['rb'] += x.get('rr_berat', 0)
ikd = json.loads((REPO / 'public/data/inarisk/ikd.json').read_text(encoding='utf-8'))
jw = json.loads((REPO / 'public/data/inarisk/jiwa.json').read_text(encoding='utf-8'))
ik_last = {}
for kode, _n, _p, th, nilai, kelas in ikd['daftar']:
    if nilai is None or kode not in jw['kab']:
        continue
    if kode not in ik_last or th > ik_last[kode][0]:
        ik_last[kode] = (th, nilai, kelas)
pap = collections.Counter()
for k, v in jw['kab'].items():
    pap[k[:2]] += v['terpapar'][2]   # indeks 2 = Banjir (urutan jw['bencana'])
ikp = collections.defaultdict(list)
for k, v in ik_last.items():
    ikp[k[:2]].append(v)
n_ikd_rendah = sum(1 for v in ik_last.values() if v[2] == 'Rendah')
t_ikd_rendah = A('ina.ikd_rendah', n_ikd_rendah, 'kabupaten/kota', 'dibi', S_INA, '2026-11-24')
t_ikd_n = A('ina.ikd_n', len(ik_last), 'kabupaten/kota', 'dibi', S_INA, '2026-11-24')
t_pap_nas = A('ina.pap_banjir', round(sum(pap.values()) / 1e6, 1), 'juta jiwa', 'dibi', S_INA, '2026-11-24')
# peta kejadian
PETA = sorted([[PROV[k], d26[k]['n']] for k in PROV], key=lambda r: -r[1])
tulis_csv('peta_prov.csv', ['provinsi', 'kejadian'], PETA)
tulis_csv('top_prov.csv', ['provinsi', 'kejadian'], PETA[:10])
t_n26 = A('dibi.n26', sum(r[1] for r in PETA), 'kejadian', 'dibi', S_DIBI26, '2026-11-23')
KOMP = collections.defaultdict(collections.Counter)
for x in dk['kejadian']:
    if x['tanggal'] >= '2026-01-01' and x.get('bencana', 1) != 0 and any(s_ in x['jenis'] for s_ in BASAH):
        j = x['jenis']
        ruas = 'banjir' if 'Banjir' in j else 'longsor' if ('Longsor' in j or 'Gerakan' in j) else 'cuaca'
        KOMP[KODE_P.get(NAMA_DIBI.get(x['prov'], x['prov']), x['prov_kode'])][ruas] += x.get('kejadian', 1)
TOP8 = sorted(KOMP, key=lambda k: -sum(KOMP[k].values()))[:8]
tulis_csv('komposisi.csv', ['provinsi', 'banjir', 'cuaca', 'longsor'], [[SINGKAT_K.get(PROV[k], PROV[k]), KOMP[k]['banjir'], KOMP[k]['cuaca'], KOMP[k]['longsor']] for k in TOP8])
t_komp_banjir = A('dibi.komp_banjir_persen', round(100 * sum(v['banjir'] for v in KOMP.values()) / sum(sum(v.values()) for v in KOMP.values()), 1), 'persen', 'dibi', S_DIBI26, '2026-11-23')
t_top3 = A('dibi.top3_persen', round(100 * sum(r[1] for r in PETA[:3]) / sum(r[1] for r in PETA), 1), 'persen', 'dibi', S_DIBI26, '2026-11-23')
# matriks kapasitas lawan paparan
SINGKAT = {'Aceh': 'Aceh', 'Sumatera Utara': 'Sumut', 'Sumatera Barat': 'Sumbar', 'Riau': 'Riau', 'Jambi': 'Jambi',
           'Sumatera Selatan': 'Sumsel', 'Bengkulu': 'Bengkulu', 'Lampung': 'Lampung', 'Kep. Bangka Belitung': 'Babel',
           'Kepulauan Riau': 'Kepri', 'DKI Jakarta': 'DKI', 'Jawa Barat': 'Jabar', 'Jawa Tengah': 'Jateng', 'DI Yogyakarta': 'DIY',
           'Jawa Timur': 'Jatim', 'Banten': 'Banten', 'Bali': 'Bali', 'Nusa Tenggara Barat': 'NTB', 'Nusa Tenggara Timur': 'NTT',
           'Kalimantan Barat': 'Kalbar', 'Kalimantan Tengah': 'Kalteng', 'Kalimantan Selatan': 'Kalsel', 'Kalimantan Timur': 'Kaltim',
           'Kalimantan Utara': 'Kaltara', 'Sulawesi Utara': 'Sulut', 'Sulawesi Tengah': 'Sulteng', 'Sulawesi Selatan': 'Sulsel',
           'Sulawesi Tenggara': 'Sultra', 'Gorontalo': 'Gorontalo', 'Sulawesi Barat': 'Sulbar', 'Maluku': 'Maluku', 'Maluku Utara': 'Malut',
           'Papua': 'Papua', 'Papua Barat': 'Pabar', 'Papua Selatan': 'Papsel', 'Papua Tengah': 'Papteng', 'Papua Pegunungan': 'Papeg',
           'Papua Barat Daya': 'PBD'}
MAT = []
for k in PROV:
    L = ikp.get(k, [])
    if L:
        MAT.append([SINGKAT[PROV[k]], round(sum(v[1] for v in L) / len(L), 3), round(pap[k] / 1e6, 2)])
mx = sum(r[1] for r in MAT) / len(MAT); my = sum(r[2] for r in MAT) / len(MAT)
RAWAN = sorted([r for r in MAT if r[1] < mx and r[2] > my], key=lambda r: -r[2])
tulis_csv('matriks.csv', ['provinsi', 'ikd', 'terpapar'], MAT)
t_rawan = A('ina.prov_rawan', len(RAWAN), 'provinsi', 'dibi', S_INA, '2026-11-24')
print('rawan', RAWAN)
# status darurat aktif (data SK BNPB) dan siaga Pusdalops
sd = json.loads((REPO / 'public/data/status_darurat.json').read_text(encoding='utf-8'))
SDB = collections.defaultdict(collections.Counter)
for x in sd['sk']:
    jn = (x.get('jenis') or '').lower()
    if (x.get('mulai') or '') <= '2026-11-30' <= (x.get('berakhir') or '') and 'kebakaran' not in jn and any(b in jn for b in ('banjir', 'longsor', 'cuaca', 'gelombang', 'angin', 'hidrometeorologi')):
        SDB[x['prov_kode']][x['status']] += 1
SIAGA_P = {KODE_P[r[0]]: (r[2] if r[2] != '' else 'Provinsi') for r in SIAGA}
AWAS = {'32', '36'}; SIAGA_BMKG = {'11', '12', '13', '17', '33', '61', '32', '36'}
# penerima logistik dan stok BPBD
NAMA_ALT = {'DIY': 'DI Yogyakarta', 'Kepulauan Bangka Belitung': 'Kep. Bangka Belitung'}
PEN = {KODE_P[NAMA_ALT.get(r['provinsi'], r['provinsi'])]: int(r['kabkota']) for r in csv.DictReader(open(D / 'penerima_prov.csv', encoding='utf-8'))}
STOK = []
STOK_P = {}
for r in csv.DictReader(open(D / 'stok_bpbd_mentah.csv', encoding='utf-8')):
    nm = r['prov'].split(' (')[0]
    v = [int(r[c]) if r[c] else '' for c in ('perahu', 'pompa', 'genset', 'tenda', 'matras', 'selimut')]
    STOK.append([r['prov'].replace('(Poslog Kualanamu)', '(Poslog)')] + v)
    if r['prov'] == 'Sumatera Barat':
        STOK[-1][0] = 'Sumatera Barat (Gudang UPT BNPB)'
    if 'Poslog' not in r['prov'] and r['prov'] != 'Sumatera Barat':
        STOK_P[KODE_P[nm]] = v
tulis_csv('stok_bpbd.csv', ['provinsi', 'perahu', 'pompa', 'genset', 'tenda', 'matras', 'selimut'], STOK)
S_STOK = 'Rekap persediaan BPBD dan Poslog, 8 November 2026'
t_stok_n = A('stok.prov', len(STOK_P), 'provinsi', 'kegiatan', S_STOK, '2026-11-08')
t_stok_blm = A('stok.belum', 38 - len(STOK_P), 'provinsi', 'kegiatan', S_STOK, '2026-11-08')
tulis_csv('stok_ringkas.csv', ['dampak', 'nilai', 'ikon', 'keterangan'], [
    ['Perahu', sum(x[1] or 0 for x in STOK), 'perahu', 'unit perahu terlapor, termasuk Poslog'],
    ['Pompa', sum(x[2] or 0 for x in STOK), 'pompa', 'unit pompa terlapor, termasuk Poslog'],
    ['Tenda', sum(x[4] or 0 for x in STOK), 'pengungsi', 'set tenda terlapor, termasuk Poslog'],
    ['Belum melapor', 38 - len(STOK_P), 'peringatan', 'BPBD provinsi belum melaporkan stok']])
# lampiran
L1, L2 = [], []
for k in sorted(PROV):
    c = d26[k]
    L1.append([PROV[k], c['n'], c['mh'], c['rb'], 'Awas' if k in AWAS else 'Siaga' if k in SIAGA_BMKG else '',
               SIAGA_P.get(k, ''), SDB[k]['Tanggap Darurat'] or '', SDB[k]['Transisi Darurat ke Pemulihan'] or ''])
    L = ikp.get(k, [])
    st = STOK_P.get(k)
    L2.append([PROV[k], round(pap[k] / 1e6, 2), round(sum(v[1] for v in L) / len(L), 2) if L else '', sum(1 for v in L if v[2] == 'Rendah') if L else '',
               PEN.get(k, ''), st[0] if st else '', st[1] if st else '', st[3] if st else ''])
tulis_csv('lamp1.csv', ['provinsi', 'kejadian', 'mh', 'rb', 'bmkg', 'siaga', 'tanggap', 'transisi'], L1)
tulis_csv('lamp2.csv', ['provinsi', 'pap', 'ikd', 'rendah', 'penerima', 'perahu', 'pompa', 'tenda'], L2)
t_roni = A('iklim.roni', 1.97, 'derajat Celsius', 'bmkg-musim', 'NOAA, RONI Agustus sampai Oktober 2026', '2026-10-31')
t_dmi = A('iklim.dmi', 0.76, 'derajat Celsius', 'bmkg-musim', 'NOAA OISST, DMI rerata empat minggu', '2026-09-27')


def dat(csv_, kolom, sumber, keyakinan='resmi'):
    return {'csv': csv_, 'kolom': kolom, 'keyakinan': keyakinan, 'sumber': sumber}


KISI = [{'nama': 'dampak'}, {'nama': 'nilai', 'fmt': '0'}, {'nama': 'ikon'}, {'nama': 'keterangan'}]
KET_PB = 'BNPB adalah Badan Nasional Penanggulangan Bencana. BPBD adalah Badan Penanggulangan Bencana Daerah.'

slide = []
# 1 sampul
slide.append({'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.9,
              'foto': 'foto/kepala-rakor-medan.jpg', 'kredit': KR_KABAN, 'kota': 'Jakarta',
              'penyaji': {'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)',
                          'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'},
              'tanpa_kepada': 'pemilik 29 Nov 2026: pil Disampaikan kepada gausah'})
# 2 daftar isi
slide.append({'jenis': 'daftar-isi'})

# 3 KRIS
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'grafik', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'KRIS: kekuatan ada pada pilinan pusat dan daerah',
    'judul': 'Kekuatan penanggulangan bencana terletak pada {{sorot:pilinan pusat dan daerah}}, seperti empat untai yang dipilin menjadi satu tali',
    'sumber': 'Prinsip kerja KRIS BNPB; BNPB, 17 November 2026',
    'keterangan': 'KRIS adalah Kolaborasi, Responsif, Integratif, dan Sinkronisasi, cara kerja BNPB dalam setiap penanganan bencana. ' + KET_PB,
    'foto_sisi': {'foto': 'foto/kris-rakor-jatim.jpg', 'sisi': 'kanan', 'lebar': 0.33,
                  'keterangan': 'Rapat koordinasi lintas lembaga, Jawa Timur, 23 Oktober 2026', 'kredit': KR_KRIS},
    'susun': 'vertikal', 'tinggi': [0.5, 0.5], 'rasio': 1.0,
    'utama': [{'judul': 'Empat untai KRIS', 'ikon': 'lembaga', 'kolom_teks': {'mode': 'kartu', 'huruf_maks': 15, 'kolom': [
        {'judul': 'Kolaborasi', 'ikon': 'lembaga', 'isi': 'Pemerintah pusat dan daerah bersama TNI dan Polri bekerja untuk satu tujuan.'},
        {'judul': 'Responsif', 'ikon': 'peringatan', 'isi': 'Peringatan dini segera diubah menjadi penetapan status dan tindakan di lapangan.'},
        {'judul': 'Integratif', 'ikon': 'satu-data', 'isi': 'Data dan sumber daya pusat dan daerah dipadukan di bawah satu komando.'},
        {'judul': 'Sinkronisasi', 'ikon': 'kalender', 'isi': 'Waktu dan peran setiap lembaga diselaraskan agar tidak tumpang tindih.'}]}},
        {'judul': 'Rope analogy: untai yang dipilin lebih kuat daripada untai yang lepas', 'ikon': 'ringkasan',
         'foto': [{'berkas': 'foto/g-kris.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 4 ringkasan
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'navigasi', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'Ringkasan: ancaman memuncak, siaga darurat sebagai jembatan, dukungan pusat siap',
    'judul': 'Puncak musim hujan pada Desember menuntut daerah {{sorot:menetapkan status siaga darurat lebih awal}} agar dukungan pusat segera masuk',
    'sumber': 'BMKG, November 2026; Pusdalops BNPB, 29 November 2026; DIBI BNPB; Perban BNPB Nomor 4 Tahun 2020',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-ringkas.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 5 kejadian per bulan
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'grafik', 'judul_bentuk': 'temuan', 'cut_off': False, 
    'pesan': 'Desember adalah bulan dengan kejadian hidrometeorologi basah terbanyak',
    'judul': f'Desember 2025 mencatat {t_des} kejadian hidrometeorologi basah, {{{{sorot:terbanyak dalam dua belas bulan terakhir}}}}',
    'sumber': 'DIBI BNPB, Desember 2025 sampai 23 November 2026; Infografis BNPB, 28 November 2026',
    'keterangan': 'Hidrometeorologi basah mencakup banjir dan tanah longsor, termasuk cuaca ekstrem dan gelombang pasang. Bulan November 2026 dihitung sampai 23 November. DIBI adalah Data dan Informasi Bencana Indonesia milik BNPB.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-bulan.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 6 peta kejadian 2026 per provinsi (infografis) dengan penekanan hidromet basah
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'peta', 'judul_bentuk': 'temuan', 'cut_off': False,
    'pesan': 'Sebaran kejadian bencana 2026 per provinsi dan porsi hidrometeorologi basah',
    'judul': f'Sebanyak {t_inf_basah} dari {t_total} kejadian bencana 2026 adalah hidrometeorologi basah, dan {{{{sorot:laporan daerah yang lengkap}}}} menjadi dasar keputusan',
    'sumber': 'Infografis BNPB, 28 November 2026; DIBI BNPB per 23 November 2026; InaRISK; media daring; Perban BNPB 4/2020, Pasal 4',
    'keterangan': 'Angka per provinsi pada peta mencakup semua jenis bencana, termasuk karhutla. Kab/kota yang belum tercatat dihitung dari catatan banjir, longsor, cuaca ekstrem, dan gelombang pasang DIBI sejak 1 Januari sampai 23 November 2026; penduduk terpapar banjir dari InaRISK. Contoh banjir dari berita Bisnis, Suara, Kompas, RRI, Antara, dan Hallobanua. Batas laporan tiga hari mengikuti Peraturan BNPB tentang Penggunaan Dana Siap Pakai. Batas provinsi untuk ilustrasi.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-peta.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 6b komposisi hidromet basah per provinsi


S_RR = 'BNPB, laporan percepatan rehabilitasi dan rekonstruksi pascabencana, November 2026'
t_rr_butuh = A('rr.kebutuhan', 100.1, 'triliun rupiah', 'kegiatan', 'Rencana Induk Percepatan Rehabilitasi dan Rekonstruksi Pascabencana Sumatra 2026-2028, Mendagri selaku Ketua Satgas PRR, 5 Agustus 2026', '2026-08-05')
t_hibah = A('rr.hibah', 564.57, 'miliar rupiah', 'kegiatan', 'BNPB, Hibah Rehabilitasi dan Rekonstruksi TA 2026', '2026-11-27')
t_hibah_n = A('rr.hibah_pemda', 36, 'pemerintah daerah', 'kegiatan', 'BNPB, Hibah Rehabilitasi dan Rekonstruksi TA 2026', '2026-11-27')

# 6 pelajaran Sumatra
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'panel', 'judul_bentuk': 'temuan', 'cut_off': False, 'rasio': 1.0,
    'pesan': 'Pelajaran banjir dan longsor Sumatra akhir 2025',
    'judul': f'Banjir dan longsor di {t_sum_prov} provinsi Sumatra pada akhir November 2025 menjadi {{{{sorot:pelajaran mahal}}}} untuk bersiap lebih awal',
    'sumber': 'DIBI BNPB, 15 November sampai 31 Desember 2025',
    'keterangan': 'Angka dari dasbor DIBI untuk tiga provinsi terdampak di Sumatra, termasuk laporan susulan. Sebagian wilayah masih berstatus transisi darurat ke pemulihan.',
    'foto_sisi': {'foto': 'foto/banjir-aceh-tamiang-potong.jpg', 'sisi': 'kanan', 'lebar': 0.34,
                  'keterangan': 'Banjir Aceh Tamiang, Desember 2025', 'kredit': KR_TAMIANG},
    'susun': 'vertikal', 'tinggi': [0.55, 0.45],
    'utama': [{'judul': 'Dampak banjir dan longsor Sumatra, akhir 2025', 'ikon': 'jiwa',
               'kisi_ikon': {'kolom': 4, 'sorot': 0, 'data': dat('data/hb/sumatra25.csv', KISI, S_SUM)}},
              {'judul': 'Yang perlu dilakukan lebih awal', 'ikon': 'peringatan', 'daftar_ikon': {'mode': 'baris', 'baris': [
                  {'ikon': 'peringatan', 'judul': 'Tindak lanjuti peringatan dini', 'isi': 'Peringatan BMKG segera diikuti penetapan status dan kesiapan evakuasi.'},
                  {'ikon': 'pengungsi', 'judul': 'Siapkan evakuasi dan pengungsian', 'isi': 'Jalur evakuasi dan tempat pengungsian disiapkan sebelum hujan memuncak.'},
                  {'ikon': 'lembaga', 'judul': 'Pastikan komando dan logistik', 'isi': 'Posko beserta logistik dan peralatan siap di daerah rawan sejak awal musim.'}]}}]})

# 6c ongkos pemulihan Sumatra
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'grafik', 'judul_bentuk': 'temuan', 'cut_off': False,
    'pesan': 'Ongkos pemulihan Sumatra sesudah bencana akhir 2025',
    'judul': f'Pemulihan banjir dan longsor akhir 2025 di tiga provinsi Sumatra {{{{sorot:membutuhkan biaya}}}} Rp{t_rr_butuh[:-2]}|fmt=1}}}} triliun',
    'sumber': 'Laporan RR BNPB per 27 November 2026; Rencana Induk Percepatan RR V2',
    'keterangan': 'Anggaran mengikuti Rencana Induk Percepatan Rehabilitasi dan Rekonstruksi; tiap program masih memerlukan desain teknis dan verifikasi. Jumlah rumah yang dibantu per 27 November 2026 menurut laporan daerah. APIP adalah Aparat Pengawasan Intern Pemerintah.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-pulsum.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 7 ancaman BMKG
t_rawan_des = A('kita.rawan_des', 120, 'kabupaten/kota', 'dibi', 'Pola kejadian DIBI 2008 sampai 2025, sistem prakiraan BNPB', '2026-11-29')
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'peta', 'judul_bentuk': 'temuan', 'cut_off': False, 'rasio': 0.56,
    'pesan': 'Ancaman ke depan menurut BMKG',
    'judul': f'BMKG memperingatkan hujan lebat di {A("bmkg.sepekan_prov", 18, "provinsi", "bmkg-pd", "BMKG, prakiraan sepekan 27 November sampai 3 Desember 2026", "2026-11-26")} provinsi pada awal Desember, saat {{{{sorot:puncak musim hujan tiba}}}}',
    'sumber': 'BMKG, peringatan dini dasarian III November, prakiraan sepekan, prediksi musim hujan 2026/2027; DIBI BNPB 2008 sampai 2025',
    'keterangan': f'Persentase daratan dihitung BMKG dari wilayah yang pola musimnya sama (zona musim). El Nino diukur dengan indeks RONI (+{t_roni[:-2]}|fmt=2}}}}); IOD adalah selisih suhu muka laut Samudra Hindia barat dan timur (+{t_dmi[:-2]}|fmt=2}}}}). Bulan rawan dihitung dari bulan puncak kejadian hidrometeorologi basah tiap kab/kota di DIBI.',
    'utama': {'judul': 'Peringatan dini curah hujan tinggi BMKG, dasarian III November', 'ikon': 'cuaca-ekstrem',
              'foto': [{'berkas': 'foto/bmkg-pd-dasarian3-nov.jpg', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1},
    'panel': {'judul': 'Yang perlu diwaspadai pada Desember', 'ikon': 'peringatan', 'daftar_ikon': {'mode': 'baris', 'baris': [
        {'ikon': 'banjir', 'judul': 'Peringatan Awas dan Siaga', 'isi': f'Awas di Lebak dan Sukabumi; Siaga di {t_siaga_prov} provinsi.'},
        {'ikon': 'cuaca-ekstrem', 'judul': 'Hujan lebat awal Desember', 'isi': 'Siaga hujan lebat BMKG sampai 3 Desember.'},
        {'ikon': 'kalender', 'judul': 'Puncak musim hujan', 'isi': f"Desember, di {A('bmkg.zom_puncak_p', 36.9, 'persen', 'bmkg-musim', 'BMKG, Prediksi Musim Hujan 2026/2027', '2026-10-02').replace('}}', '|persen}}')} wilayah daratan."},
        {'ikon': 'wilayah', 'judul': 'Bulan rawan Desember', 'isi': f'{t_rawan_des} kab/kota punya pola puncak kejadian pada Desember.'},
        {'ikon': 'naik', 'judul': 'Musim hujan datang terlambat', 'isi': f"Di {t_zom_mundur_p.replace('}}', '|persen}}')} wilayah daratan akibat El Nino dan IOD positif."}]}}})

# 8b matriks kapasitas lawan paparan
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'matriks', 'judul_bentuk': 'temuan', 'cut_off': False, 
    'pesan': 'Paparan banjir tinggi bertemu kapasitas daerah rendah',
    'judul': f'Sebanyak {t_rawan} provinsi berpaparan banjir tinggi masih berkapasitas di bawah rata-rata, dan {t_ikd_rendah} kab/kota {{{{sorot:berkapasitas rendah}}}}',
    'sumber': 'InaRISK BNPB, pemutakhiran 24 November 2026',
    'keterangan': 'Indeks Kapasitas Daerah (IKD) memakai nilai terbaru tiap kab/kota, lalu dirata-rata per provinsi. Penduduk terpapar adalah penduduk di zona bahaya banjir InaRISK. Nama provinsi disingkat, misalnya Sumut untuk Sumatera Utara dan Sulsel untuk Sulawesi Selatan. Garis putus adalah rata-rata seluruh provinsi; Kalimantan Barat berada tepat di sekitar garis rata-rata kapasitas.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-matriks.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 8 status siaga darurat saat ini
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'tabel', 'judul_bentuk': 'temuan', 'cut_off': False, 'rasio': 0.64,
    'pesan': 'Status siaga darurat baru ditetapkan sebagian daerah',
    'judul': f'Peringatan Awas dan Siaga BMKG berlaku di {t_siaga_prov} provinsi, tetapi baru {t_siaga_prv} provinsi dan {t_siaga_kab} kab/kota yang {{{{sorot:berstatus siaga darurat}}}}',
    'sumber': 'Pusdalops BNPB, 29 November 2026; BMKG, peringatan dini hujan dasarian III November 2026',
    'keterangan': 'Total menurut Pusdalops; tabel memuat wilayah yang tertera pada peta. Lampung menetapkan status di tingkat provinsi. Banten dan Bengkulu serta Jawa Tengah berperingatan Siaga BMKG tanpa wilayah berstatus siaga darurat. Pusdalops adalah Pusat Pengendalian Operasi BNPB.',
    'utama': {'judul': 'Wilayah berstatus siaga darurat hidrometeorologi basah', 'ikon': 'wilayah',
              'data': dat('data/hb/siaga.csv', [{'nama': 'provinsi', 'kepala': 'Provinsi'}, {'nama': 'wilayah', 'kepala': 'Kabupaten/kota'},
                                                 {'nama': 'jumlah', 'kepala': 'Jumlah', 'fmt': '0'}], S_PUSD)},
    'panel': {'judul': 'Status dan peringatan', 'ikon': 'peringatan',
              'kisi_ikon': {'kolom': 2, 'sorot': 0, 'data': dat('data/hb/status_ringkas.csv', KISI, f'{S_PUSD}; BMKG, dasarian III November 2026')}}})

# 9 tiga status
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'panel', 'judul_bentuk': 'deskriptif', 'cut_off': False, 
    'pesan': 'Siaga darurat adalah jembatan antara kesiapsiagaan dan tanggap darurat',
    'judul': 'Status siaga darurat menjadi {{sorot:jembatan}} antara kesiapsiagaan dan tanggap darurat, sehingga dukungan pusat dapat masuk sebelum bencana terjadi',
    'sumber': 'BNPB, Pedoman Penetapan Status Keadaan Darurat (2016); PP 21/2008, Pasal 23; Juklak BNPB 3/2022',
    'keterangan': 'Siaga darurat hanya untuk ancaman yang perkembangannya dapat dipantau sistem peringatan dini dan tidak mendadak. Status naik ke provinsi bila bupati atau wali kota menyatakan tidak mampu, dikuatkan rapid assessment BPBD provinsi; kenaikan ke nasional mengikuti cara yang sama. Perpanjangan ditetapkan dengan keputusan perpanjangan. ' + KET_PB,
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-status.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 10 mekanisme permohonan dukungan
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'grafik', 'judul_bentuk': 'temuan', 'cut_off': False, 'rasio': 0.76, 
    'pesan': 'Mekanisme penetapan status dan permohonan dukungan',
    'judul': f'Dukungan Dana Siap Pakai dapat dimohonkan {{{{sorot:sejak status ditetapkan}}}} melalui surat kepala daerah yang dilampiri {t_dok} dokumen pokok',
    'sumber': 'Perban BNPB Nomor 4 Tahun 2020, Pasal 4; Pedoman Penetapan Status Keadaan Darurat Bencana (2016)',
    'keterangan': 'Daftar dokumen berlaku untuk bupati atau wali kota; permohonan gubernur melampirkan lima dokumen tanpa laporan ancaman terpisah. Dana Siap Pakai adalah dana yang selalu tersedia di BNPB untuk keadaan darurat bencana. Posko adalah Pos Komando Penanganan Darurat Bencana. ' + KET_PB,
    'utama': {'judul': 'Alur dari ancaman sampai dukungan pusat', 'ikon': 'regulasi', 'foto': [{'berkas': 'foto/g-mekanisme.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1},
    'panel': {'judul': 'Dokumen pokok', 'ikon': 'regulasi', 'daftar_ikon': {'mode': 'baris', 'baris': [
        {'ikon': 'regulasi', 'judul': 'Keputusan status', 'isi': 'Keputusan kepala daerah.'},
        {'ikon': 'lembaga', 'judul': 'Keputusan posko', 'isi': 'Pos komando darurat.'},
        {'ikon': 'kalender', 'judul': 'Rencana operasi', 'isi': 'Kegiatan dan batas waktu.'},
        {'ikon': 'pembiayaan', 'judul': 'Rincian kebutuhan', 'isi': 'Anggaran yang diminta.'},
        {'ikon': 'data', 'judul': 'Kajian kebutuhan', 'isi': 'Dari instansi teknis.'},
        {'ikon': 'peringatan', 'judul': 'Laporan ancaman', 'isi': 'Ancaman atau kejadian.'}]}}})

# 11 dukungan siaga vs tanggap
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'panel', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'Dukungan yang bisa diminta saat siaga dan saat tanggap darurat',
    'judul': 'Dukungan pusat saat siaga darurat {{sorot:mencegah korban}}, sedangkan saat tanggap darurat menyelamatkan warga dan memenuhi kebutuhan dasar',
    'sumber': 'Perban BNPB Nomor 4 Tahun 2020; UU Penanggulangan Bencana (2007), Pasal 50',
    'keterangan': 'Kemudahan akses berlaku selama status keadaan darurat, antara lain untuk pengerahan sumber daya dan pengadaan barang dan jasa. OMC adalah Operasi Modifikasi Cuaca. ' + KET_PB,
    
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-dukungan.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 11b dukungan berlanjut sampai pemulihan
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'panel', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'Dukungan pusat berlanjut sampai pemulihan',
    'judul': 'Dukungan pusat berlanjut sampai pemulihan, dan {{sorot:data penerima yang rapi sejak tanggap darurat}} mempercepat cairnya bantuan rumah',
    'sumber': 'Perban BNPB 4/2024; Juklak BNPB 9/2024; Kepka BNPB 393/2026 tentang bantuan rumah rusak',
    'keterangan': 'Nilai rusak sedang dan rusak ringan adalah nilai transfer per unit pada bantuan stimulan tahap I Sumatra. Rencana rehab-rekon disusun dari hasil kajian kebutuhan pascabencana (Jitupasna). RKA adalah Rencana Kegiatan dan Anggaran. DAK adalah Dana Alokasi Khusus; SBSN adalah Surat Berharga Syariah Negara; PHLN adalah Pinjaman dan Hibah Luar Negeri.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-pulalur.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 12 peringatan dini dan kesiapsiagaan
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'peta', 'judul_bentuk': 'temuan', 'cut_off': False, 'rasio': 1.0,
    'pesan': 'Sistem peringatan dini dan kesiapsiagaan daerah diperkuat',
    'judul': 'Sirene peringatan dini terpasang di {{angka:keg.sirene_kab}} kabupaten/kota, dan SOP {{sorot:peringatan ke aksi dini}} banjir sedang diperkuat bersama Kementerian PU dan BMKG',
    'sumber': 'BNPB, bahan kegiatan kesiapsiagaan hidrometeorologi basah, 29 November 2026',
    'keterangan': 'IDRIP adalah program sirene peringatan dini hasil kerja sama Indonesia dengan Bank Dunia. BPBD adalah Badan Penanggulangan Bencana Daerah.',
    'utama': {'judul': '', 'tanpa_kepala': True, 'ikon': 'ringkasan', 'foto': [{'berkas': 'foto/g-sirene.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}})

# 13 komando dan apel
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'grafik', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'Apel kesiapsiagaan dan penguatan sistem komando',
    'judul': 'Apel kesiapsiagaan dan penguatan sistem komando memastikan {{sorot:peringatan dini langsung menjadi penugasan}} di lapangan',
    'sumber': 'BNPB, bahan kegiatan 29 November 2026; Perka BNPB Nomor 3 Tahun 2016 tentang SKPDB',
    'keterangan': 'Pusdalops adalah Pusat Pengendalian Operasi. TRC adalah Tim Reaksi Cepat. ' + KET_PB,
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-komando.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 14 OMC
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'panel', 'judul_bentuk': 'temuan', 'cut_off': False,
    'pesan': 'Operasi Modifikasi Cuaca di Aceh dan Sumatra',
    'judul': f'Kejadian bencana di Aceh turun dari {t_omc_a} menjadi {t_omc_b} {{{{sorot:selama Operasi Modifikasi Cuaca}}}}',
    'sumber': 'BNPB, laporan OMC, 28 November 2026',
    'keterangan': 'Angka membandingkan periode sebelum dan selama operasi. Bahan semai adalah garam dan kapur tohor. OMC dilaksanakan BNPB bersama BMKG dan BRIN serta TNI AU.',
    'rasio': 0.62,
    'panel': {'judul': 'Dokumentasi operasi', 'ikon': 'cuaca-ekstrem',
              'foto': [{'berkas': 'foto/g-omcfoto.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1},
    'susun': 'vertikal', 'tinggi': [0.5, 0.5],
    'utama': [{'judul': 'Hasil OMC di Aceh', 'ikon': 'cuaca-ekstrem',
               'kisi_ikon': {'kolom': 4, 'sorot': 3, 'kartu': [
                   {'ikon': 'kalender', 'nilai': A('omc.sorti', 23, 'sorti', 'omc', S_OMC, '2026-11-28'), 'label': 'sorti penerbangan semai awan'},
                   {'ikon': 'cuaca-ekstrem', 'nilai': A('omc.ton', 20.4, 'ton', 'omc', S_OMC, '2026-11-28'), 'label': 'ton bahan semai garam dan kapur tohor'},
                   {'ikon': 'turun', 'nilai': A('omc.hujan', 26.97, 'persen', 'omc', S_OMC, '2026-11-28').replace('}}', '|fmt=2|persen}}'), 'label': 'penurunan rata-rata hujan harian'},
                   {'ikon': 'turun', 'nilai': A('omc.kejadian', 50.91, 'persen', 'omc', S_OMC, '2026-11-28').replace('}}', '|fmt=2|persen}}'), 'label': 'penurunan kejadian bencana'}]}},
              {'judul': 'Rencana tindak lanjut', 'ikon': 'kalender', 'daftar_ikon': {'mode': 'baris', 'baris': [
                  {'ikon': 'wilayah', 'judul': 'Aceh', 'isi': 'Operasi diusulkan diperpanjang sampai awal Desember.'},
                  {'ikon': 'banjir', 'judul': 'Sumatera Utara', 'isi': 'Dukungan darurat banjir dan longsor dengan prioritas Tapanuli.'},
                  {'ikon': 'cuaca-ekstrem', 'judul': 'Sumatera Barat', 'isi': 'Rencana tambahan satu pesawat CASA TNI AU.'}]}}]})

# 15 pengadaan logistik dan peralatan
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'grafik', 'judul_bentuk': 'temuan', 'cut_off': False, 'rasio': 1.0,
    'pesan': 'Pengadaan logistik dan peralatan 2026 untuk BPBD',
    'judul': f'Logistik pengadaan 2026 dikirim ke BPBD di {t_kk} kabupaten/kota untuk {{{{sorot:memperkuat penanganan awal}}}} pada puncak musim hujan',
    'sumber': S_LOG,
    'keterangan': 'Sebagian barang pengadaan menjadi stok penyangga di gudang BNPB, jadi jumlah yang dikirim ke regional lebih kecil dari jumlah pengadaan. ' + KET_PB,
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-logistik.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 16 stok penyangga gudang
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'panel', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'Stok penyangga gudang BNPB',
    'judul': 'Stok penyangga di gudang Jatiasih dan UPT Sumatera Barat {{sorot:siap dikirim}} bila daerah membutuhkan tambahan logistik dan peralatan',
    'sumber': 'BNPB, buffer stock gudang Jatiasih dan UPT Sumatera Barat, 29 November 2026',
    'keterangan': 'Hanya barang berkondisi baik. Angka Jatiasih menggabungkan stok gudang dengan barang pengadaan 2026 yang belum didistribusikan. UPT adalah Unit Pelaksana Teknis.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-stok.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 16b bantuan per provinsi, bagian barat
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'tabel', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'Bantuan logistik dan peralatan per provinsi, Sumatra sampai Nusa Tenggara',
    'judul': 'Setiap BPBD provinsi dan kab/kota menerima logistik dan peralatan, dengan pengiriman ke wilayah barat {{sorot:tuntas pertengahan Desember}}',
    'sumber': 'BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026',
    'keterangan': 'Pada kolom BPBD, angka pertama adalah BPBD provinsi dan angka kedua adalah jumlah BPBD kab/kota penerima. DKI Jakarta hanya tingkat provinsi karena kota administrasi belum memiliki BPBD. Jumlah per kab/kota mengikuti kelas Indeks Risiko Bencana Indonesia (IRBI). Peralatan termasuk tambahan 2025 tahap II; tenda dan lampu dihitung dari jumlah penerima.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-lprov1.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 16c bantuan per provinsi, bagian timur
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'tabel', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'Bantuan logistik dan peralatan per provinsi, Kalimantan sampai Papua',
    'judul': 'Pengiriman ke Kalimantan, Sulawesi, Maluku, dan Papua {{sorot:dimulai lebih awal}} karena jarak tempuhnya lebih jauh',
    'sumber': 'BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026',
    'keterangan': 'Baris terakhir adalah total seluruh provinsi. Total distribusi lebih kecil dari jumlah pengadaan karena sebagian barang menjadi stok penyangga di gudang BNPB. Mobil rescue dari rencana induk pemulihan tiga provinsi Sumatra tidak termasuk.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-lprov2.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 16d hibah rehabilitasi dan rekonstruksi 2026
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'grafik', 'judul_bentuk': 'temuan', 'cut_off': False,
    'pesan': 'Hibah rehabilitasi dan rekonstruksi 2026',
    'judul': f'Hibah rehabilitasi dan rekonstruksi Rp{t_hibah[:-2]}|fmt=2}}}} miliar untuk {t_hibah_n} pemerintah daerah, dengan {{{{sorot:tenggat permintaan penyaluran}}}} pada pekan pertama Desember 2026',
    'sumber': 'Laporan RR BNPB per 27 November 2026; Perban BNPB 4/2024',
    'keterangan': 'SPPH adalah Surat Penetapan Pemberian Hibah. RKA adalah Rencana Kegiatan dan Anggaran. Hibah difokuskan pada sektor tertentu sesuai kajian kebutuhan pascabencana daerah penerima.',
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-hibah.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 17 peran lintas instansi
slide.append({
    'jenis': 'bebas', 'jenis_slide': 'panel', 'judul_bentuk': 'deskriptif', 'cut_off': False, 'rasio': 1.0, 
    'pesan': 'Peran lintas instansi',
    'judul': 'Penanganan bencana hidrometeorologi basah menuntut {{sorot:peran yang jelas}} dari kementerian, lembaga, TNI, Polri, dan pemerintah daerah',
    'sumber': 'BNPB, bahan kegiatan 29 November 2026; UU Penanggulangan Bencana (2007)',
    'keterangan': 'Basarnas adalah Badan Nasional Pencarian dan Pertolongan. Kemenko PMK adalah Kementerian Koordinator Bidang Pembangunan Manusia dan Kebudayaan. ' + KET_PB,
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-peran.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 18 arahan Kepala BNPB (tabel)
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'tabel', 'judul_bentuk': 'deskriptif', 'cut_off': False, 'rasio': 1.0,
    'pesan': 'Arahan kepada kepala daerah',
    'judul': 'Delapan arahan kepada gubernur dan bupati/wali kota untuk {{sorot:bertindak sebelum puncak musim hujan}}',
    'sumber': 'Perban BNPB 4/2020 dan 4/2024; Pedoman Penetapan Status Keadaan Darurat (2016); InaRISK BNPB',
    'keterangan': 'Bila status belum ditetapkan, Dana Siap Pakai juga dapat diberikan melalui penetapan Status Keadaan Tertentu oleh Kepala BNPB (Perban BNPB Nomor 4 Tahun 2020, Pasal 7).',
    'utama': {'judul': '', 'tanpa_kepala': True, 'ikon': 'lembaga', 'foto': [{'berkas': 'foto/g-arahan.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}})

# 18b penekanan Kepala BNPB, layar penuh (pemilik 30 Nov 2026)
slide.append({
    'jenis': 'bebas', 'tanpa_kepala_slide': True, 'pembatas': True, 'cut_off': False,
    'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-pesan.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# 19 penutup
slide.append({'jenis': 'penutup', 'foto': 'foto/banjir-aceh-tamiang.jpg', 'kredit': KR_TAMIANG,
              'laporan': 'Kesiapsiagaan Menghadapi Bencana Hidrometeorologi Basah, paparan Kepala BNPB dalam rapat koordinasi bersama Menteri Dalam Negeri'})

(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')

spek = {
    '_catatan': 'Dibangun dari spek/bangun_spek.py.',
    'arah': 'Pemilik 29 Nov 2026: buat baru tanpa mengacu deck Antigravity; penekanan arahan Kepala BNPB kepada kepala daerah (SE Kepala BNPB 4/2026), '
            'mekanisme status siaga dan tanggap darurat beserta dukungannya, data kegiatan BNPB sebagai pelengkap tanpa nama deputi, '
            'tanpa nama perusahaan OMC, slide KRIS dan rope analogy, data sistem.',
    'pesan_kunci': 'Puncak musim hujan pada Desember menuntut kepala daerah menetapkan status siaga darurat lebih awal agar dukungan pusat segera masuk.',
    'judul_dokumen': 'Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah',
    'subjek_dokumen': 'Paparan Kepala BNPB dalam Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah bersama Menteri Dalam Negeri',
    'basi_boleh': {'sum.*': 'pelajaran kejadian banjir dan longsor Sumatra akhir 2025, dikutip sebagai rujukan',
                   'dibi.des25': 'pembanding musim hujan lalu',
                   'dsp.*': 'pasal peraturan yang berlaku, bukan data berkala'},
    'tanpa_alur': 'pemilik 30 Nov 2026: arahan ditampilkan sebagai tabel diagram, tanpa lampiran',
    'format': 'kajian', 'kajian': 'hidromet', 'tanggal': '2026-11-30', 'cut_off': '29 Nov 2026',
    'bagian': [{'judul': 'Kondisi dan Ancaman Bencana Hidrometeorologi Basah', 'label': 'Kondisi dan Ancaman'},
               {'judul': 'Status Siaga Darurat sebagai Jembatan Dukungan Pusat', 'label': 'Status Siaga Darurat'},
               {'judul': 'Kesiapan dan Upaya BNPB', 'label': 'Kesiapan BNPB'},
               {'judul': 'Arahan kepada Kepala Daerah', 'label': 'Arahan'}],
    'slide': slide}
# diagram satu bagian adalah satu rangkaian (seri), tiap diagram berbeda isi
_bag_seri = {0: 'kris', 1: 'kondisi', 2: 'status', 3: 'kesiapan', 4: 'arahan'}
# halaman tiap bagian (tanpa pembatas, pemilik 19 Nov 2026)
_awal = [('KRIS', 0), ('Ringkasan', 1), ('Status siaga darurat baru', 1), ('Siaga darurat adalah jembatan', 2), ('Sistem peringatan dini', 3),
         ('Arahan kepada kepala daerah', 4)]
_hal = {k: [] for k in range(0, 5)}
_bag = 1
for _n, _x in enumerate(slide, 1):
    _p = _x.get('pesan') or ''
    for _pre, _k in _awal:
        if _p.startswith(_pre):
            _bag = _k
    if _x.get('jenis') not in ('sampul', 'daftar-isi', 'penutup', 'lampiran-tabel'):
        _hal[_bag].append(_n)
        if not _x.get('seri'):
            _x['seri'] = _bag_seri[_bag]
# pembatas antarbab (pemilik 30 Nov 2026): sisipkan di depan slide pertama tiap bab; halaman bab dihitung mesin
_awal_bab = {1: 'Ringkasan', 2: 'Siaga darurat adalah jembatan', 3: 'Sistem peringatan dini', 4: 'Arahan kepada kepala daerah'}
for _k in sorted(_awal_bab, reverse=True):
    _ix = next(n for n, x in enumerate(spek['slide']) if (x.get('pesan') or '').startswith(_awal_bab[_k]))
    spek['slide'].insert(_ix, {'jenis': 'pembatas-seksi', 'bagian': _k})
print('halaman bagian', _hal)
(AKAR / 'spek' / 'hidromet-301126.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek ditulis,', len(slide), 'halaman')
