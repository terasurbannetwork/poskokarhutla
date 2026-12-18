"""Lembar periksa ringkas isian aplikasi Respon Bencana BNPB untuk Dalops dan Datin: tiap isian bernomor, pilihan jawabannya
ditulis sebagai butir.

  py data/kajian-bnpb/standar-data-bencana/04-landasan-formulir/buat_daftar_respon_ringkas.py

Isi sama dengan buat_daftar_respon.py (dibaca 15 Desember 2026), dipadatkan: tanpa perbandingan dan tanpa alur kerja meja.
"""
import datetime
import os

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

DI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(DI, '../../../..'))
NAVY = RGBColor(0x05, 0x1C, 0x2C)
ORANYE = RGBColor(0xD9, 0x60, 0x0B)
ABU = RGBColor(0x6B, 0x72, 0x80)
FONT = 'Roboto'


def P(*butir, ket='Pilihan:'):
    """Bentuk isian berupa pilihan: kalimat pembuka lalu satu butir per pilihan."""
    return (ket, list(butir))


# (judul bagian, keterangan singkat atau None, [(isian, bentuk isian)]); bentuk = teks atau (pembuka, [butir])
BAGIAN = [
    ('A. Data pelapor', None, [
        ('Melapor sebagai', P('Warga', 'Petugas BPBD')),
        ('Nama', 'Teks'),
        ('Nomor HP', 'Nomor telepon'),
        ('BPBD dan jabatan', 'Teks, khusus petugas BPBD'),
        ('Persetujuan kebijakan privasi', 'Setuju'),
    ]),
    ('B. Laporan kejadian (semua jenis bencana)',
     'Warga cukup memilih ada atau tidak ada korban; angka korban, dampak, dan kerusakan didata petugas BPBD.', [
        ('Lokasi', 'Pilih desa/kelurahan atau GPS; kecamatan, kabupaten/kota, dan provinsi terisi otomatis'),
        ('RT dan RW', 'Angka'),
        ('Jenis kejadian', P('Banjir', 'Tanah longsor', 'Gelombang pasang dan abrasi', 'Cuaca ekstrem', 'Kekeringan',
                             'Kebakaran hutan dan lahan', 'Gempa bumi', 'Tsunami', 'Erupsi gunung api',
                             'Kebakaran gedung dan permukiman', 'Lainnya')),
        ('Karakteristik (subjenis)', P('Banjir: luapan sungai, genangan, bandang, rob, lahar, tanggul atau bendungan jebol',
                                       'Tanah longsor: longsoran, jatuhan batuan, aliran bahan rombakan, gerakan tanah lambat',
                                       'Gelombang pasang dan abrasi: gelombang pasang, abrasi pantai',
                                       'Cuaca ekstrem: puting beliung, angin kencang, siklon tropis, hujan es, suhu ekstrem',
                                       'Kekeringan: meteorologis, pertanian, hidrologis',
                                       'Karhutla: hutan, lahan bukan gambut, lahan gambut',
                                       'Gempa bumi: tektonik, vulkanik, runtuhan',
                                       'Tsunami: seismik, nonseismik',
                                       'Erupsi: awan panas guguran, awan panas letusan, hujan abu, gas beracun, lontaran pijar',
                                       'Kebakaran: gedung, permukiman', ket='Pilihan menurut jenis:')),
        ('Kronologi singkat', 'Teks, paling banyak 500 huruf'),
        ('Keterangan tambahan', 'Teks, paling banyak 300 huruf'),
        ('Waktu kejadian', P('Tanggal', 'Jam', 'Zona waktu (boleh tanggal saja)', ket='Isian:')),
        ('Foto dan video', 'Dari kamera, dengan waktu dan lokasi pengambilan'),
        ('Ada korban', P('Ya', 'Tidak ada korban')),
        ('Meninggal', 'Angka (orang)'),
        ('Hilang', 'Angka (orang)'),
        ('Luka-luka', 'Angka (orang)'),
        ('Dirawat inap', 'Angka (orang)'),
        ('Orang terjebak atau tertimbun', P('Ada yang terlihat atau terdengar', 'Ada kabar, belum dipastikan', 'Tidak ada',
                                            'Belum tahu')),
        ('Butuh pertolongan medis', P('Ada luka berat, belum dibawa berobat', 'Banyak warga mendadak sakit', 'Keduanya',
                                      'Tidak ada, sudah tertangani', 'Belum tahu')),
        ('Keadaan sekarang', P('Masih berlangsung atau membesar', 'Masih ada, tidak bertambah', 'Berkurang, belum selesai',
                               'Sudah berakhir', 'Belum tahu')),
        ('Akses ke lokasi', P('Mobil dan truk bisa masuk', 'Hanya motor', 'Hanya jalan kaki', 'Perahu atau helikopter', 'Belum tahu')),
        ('Warga terancam', P('Beberapa rumah', 'Satu kampung atau dusun', 'Beberapa desa', 'Tidak ada', 'Belum tahu')),
        ('Warga sudah pindah sebelum bahaya', P('Ya, banyak', 'Ya, sebagian', 'Belum ada perintah pindah', 'Belum tahu')),
        ('Kampung terputus', P('Terputus total', 'Jalan putus, masih ada sinyal', 'Tidak ada', 'Belum tahu')),
        ('Keluarga terdampak', 'Angka (KK)'),
        ('Warga terdampak', 'Angka (orang)'),
        ('Keluarga mengungsi', 'Angka (KK)'),
        ('Warga mengungsi', 'Angka (orang)'),
        ('Titik pengungsian', 'Teks'),
        ('Rumah rusak berat', 'Angka (unit)'),
        ('Rumah rusak sedang', 'Angka (unit)'),
        ('Rumah rusak ringan', 'Angka (unit)'),
        ('Rumah terendam', 'Angka (unit), untuk banjir, tsunami, dan gelombang pasang'),
        ('Kelompok rentan', P('Bayi atau balita', 'Ibu hamil atau menyusui', 'Lansia', 'Penyandang disabilitas',
                              ket='Pilihan ganda, tanpa angka:')),
        ('Sekolah rusak', 'Angka (unit) dan nama sekolah'),
        ('Fasilitas kesehatan rusak', 'Angka (unit) dan nama fasilitas'),
        ('Tempat ibadah rusak', 'Angka (unit) dan nama tempat ibadah'),
        ('Jalan atau jembatan rusak', 'Angka (titik) dan nama jalan atau jembatan'),
        ('Jalan masih bisa dilewati', P('Semua kendaraan', 'Hanya motor dan pejalan kaki', 'Putus')),
        ('Layanan dasar terganggu', P('Listrik', 'Sinyal telepon', 'Air bersih', 'BBM atau gas', 'Pasar atau toko',
                                      'Pelabuhan, bandara, atau terminal', ket='Pilihan ganda:')),
        ('Kebutuhan mendesak', P('Makanan siap saji', 'Sembako', 'Air bersih atau air minum', 'Sandang', 'Matras atau tikar',
                                 'Tenda atau terpal', 'Family kit', 'Perlengkapan bayi dan anak', 'Obat dan layanan kesehatan',
                                 'Masker', 'Perahu karet', 'Pompa air', 'Tandon atau mobil tangki air', 'Mesin dan selang pemadam',
                                 'Karung atau bronjong', 'Alat berat', 'Gergaji mesin', 'Bahan atap', 'Genset',
                                 'Toilet atau MCK darurat', 'Lampu atau penerangan', 'Lainnya (teks)',
                                 ket='Pilihan ganda, menyesuaikan jenis bencana:')),
        ('Petugas di lokasi', P('BPBD', 'Pemadam kebakaran', 'Tim SAR', 'Petugas lain (TNI, Polri, desa, relawan)',
                                'Belum ada petugas')),
    ]),
    ('C. Isian khusus per jenis bencana', None, [
        ('Banjir: tinggi air', P('Semata kaki', 'Selutut', 'Sepinggang', 'Sedada', 'Di atas kepala')),
        ('Lahan pertanian rusak (semua jenis kecuali karhutla, gempa, kebakaran gedung)',
         P('Kurang dari 1 ha', '1 sampai 10 ha', '10 sampai 100 ha', 'Lebih dari 100 ha')),
        ('Gelombang pasang dan abrasi: pantai tergerus', P('Kurang dari 1 m', '1 sampai 5 m', 'Lebih dari 5 m')),
        ('Cuaca ekstrem: sebaran kerusakan angin', P('Satu titik', 'Satu dusun', 'Beberapa desa')),
        ('Kekeringan: keadaan air bersih', P('Masih cukup', 'Mulai sulit', 'Tidak ada air bersih')),
        ('Karhutla: luas terbakar', P('Kurang dari 1 ha', '1 sampai 5 ha', '5 sampai 25 ha', 'Lebih dari 25 ha')),
        ('Gempa bumi: guncangan dirasakan', P('SIG I: hampir tidak terasa', 'SIG II: terasa, tanpa kerusakan',
                                              'SIG III: kerusakan ringan', 'SIG IV: kerusakan sedang', 'SIG V: kerusakan berat')),
        ('Gempa bumi: gempa yang dirasakan', 'Pilih dari daftar gempa (magnitudo dan waktu)'),
        ('Tsunami: tinggi air laut', P('Semata kaki', 'Selutut', 'Sepinggang', 'Melebihi kepala')),
        ('Erupsi: tebal abu', P('Tipis seperti debu', 'Setebal koin', 'Menutupi tanah dan atap', 'Tebal')),
        ('Erupsi: jarak dari kawah', P('Kurang dari 3 km', '3 sampai 5 km', '5 sampai 10 km', 'Lebih dari 10 km')),
    ]),
    ('D. Lapor orang hilang', None, [
        ('Nama lengkap dan nama panggilan', 'Teks'),
        ('Hubungan dengan pelapor', P('Anak', 'Orang tua', 'Suami atau istri', 'Saudara kandung', 'Teman atau tetangga', 'Lainnya')),
        ('Jenis kelamin', P('Pria', 'Wanita', 'Tidak tahu')),
        ('Umur', 'Angka (tahun), tidak wajib'),
        ('Pakaian terakhir dan ciri khusus', 'Teks, tidak wajib'),
        ('Foto orang yang dicari', 'Foto, boleh dari galeri'),
        ('Nomor HP orang yang dicari', 'Nomor telepon, tidak wajib'),
        ('Tanggal dan jam terakhir terlihat', 'Tanggal; jam tidak wajib'),
        ('Desa terakhir terlihat', 'Pilih dari daftar desa'),
        ('Nomor HP pelapor dan tempat menunggu kabar', 'Nomor telepon dan teks'),
        ('Status pencarian (diisi petugas)', P('Dicari', 'Ditemukan selamat', 'Ditemukan meninggal', 'Diteruskan ke Basarnas',
                                               'Ditutup')),
    ]),
    ('E. Data lanjutan BPBD', 'Diisi tim BPBD per kejadian, per objek, sesudah laporan masuk.', [
        ('Status darurat', P('Belum ditetapkan', 'Siaga darurat', 'Tanggap darurat', 'Transisi darurat ke pemulihan')),
        ('Nomor dan tanggal SK', 'Teks dan tanggal'),
        ('Upaya penanganan', 'Teks'),
        ('Jumlah personel', 'Angka'),
        ('Nama dan telepon posko', 'Teks dan nomor telepon'),
        ('Rumah (per rumah)', P('Kepala keluarga dan NIK', 'Pemilik', 'Alamat',
                                'Tingkat kerusakan: berat, sedang, ringan, tidak rusak', 'Terendam: ya atau tidak',
                                'Status huni: dihuni, penghuni mengungsi, rata dengan tanah', 'Jumlah jiwa', '2 foto', ket='Isian:')),
        ('Prasarana (per objek)', P('Jenis: jalan, jembatan, sekolah, faskes, tempat ibadah, kantor, pasar, listrik, air, sinyal, '
                                    'irigasi, transportasi, SPBU', 'Nama dan desa', 'Tingkat kerusakan: berat, sedang, ringan',
                                    'Fungsi: putus, terbatas, berfungsi', 'Panjang rusak (m)', 'Kendaraan yang bisa lewat',
                                    'Jalur alternatif', '2 foto', ket='Isian:')),
        ('Tempat pengungsian (per tempat)', P('Nama dan desa', 'Terkonsentrasi atau tidak', 'Tipe tempat', 'Tanggal dibuka',
                                              'Kebutuhan: air, pangan, sandang, kesehatan, hunian, pendidikan',
                                              'Fasilitas: MCK, dapur umum, listrik', 'Kapasitas', '1 foto', ket='Isian:')),
        ('Pengungsi (per jiwa)', P('Tempat pengungsian', 'Nama, umur, jenis kelamin, NIK', 'Desa asal',
                                   'Kepala keluarga dan nomor HP',
                                   'Kelompok rentan: balita, hamil, menyusui, lansia, disabilitas, sakit', 'Kebutuhan khusus',
                                   'Tanggal masuk dan keluar', ket='Isian:')),
        ('Korban (per orang)', P('Status: meninggal, hilang, luka berat, luka ringan', 'Nama, umur, jenis kelamin, NIK, desa',
                                 'Kontak keluarga',
                                 'Bila hilang: lokasi dan tanggal terakhir terlihat, status pencarian',
                                 'Dirawat di atau tempat meninggal', 'Sumber konfirmasi: rumah sakit, keluarga, aparat',
                                 'Ciri-ciri', ket='Isian:')),
        ('Usaha (per objek)', P('Jenis: sawah, kebun, tambak, ternak, kios, lainnya', 'Desa',
                                'Besaran dan satuan (ha, ekor, unit)', '1 foto', ket='Isian:')),
        ('Kebutuhan dan bantuan', P('Barang: logistik, air, obat, tenda, alat berat, lainnya', 'Jumlah dan satuan',
                                    'Mendesak atau tidak', 'Tempat pengungsian atau desa',
                                    'Bantuan masuk: dari siapa, berupa apa, berapa jumlahnya', ket='Isian:')),
        ('Penutupan berkas', P('Tanggal kejadian selesai', 'Catatan penutupan', ket='Isian:')),
    ]),
]

LEBAR = (Cm(1.2), Cm(7.5), Cm(17.0))                      # lanskap, isi 25,7 cm


def gaya(run, ukuran=10, tebal=False, warna=None):
    run.font.name = FONT
    run.font.size = Pt(ukuran)
    run.font.bold = tebal
    if warna:
        run.font.color.rgb = warna


def isi_sel(sel, warna):
    tcPr = sel._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    for k, v in (('w:val', 'clear'), ('w:color', 'auto'), ('w:fill', warna)):
        shd.set(qn(k), v)
    tcPr.append(shd)


def atur_baris(baris, kepala=False):
    trPr = baris._tr.get_or_add_trPr()
    c = OxmlElement('w:cantSplit')
    c.set(qn('w:val'), 'true')
    trPr.append(c)
    if kepala:
        h = OxmlElement('w:tblHeader')
        h.set(qn('w:val'), 'true')
        trPr.append(h)


def tabel(doc, baris_isi, mulai, judul_kolom=('No', 'Isian', 'Bentuk isian'), lebar=LEBAR):
    t = doc.add_table(rows=1, cols=len(judul_kolom))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for sel, jk, w in zip(t.rows[0].cells, judul_kolom, lebar):
        sel.width = w
        isi_sel(sel, '051C2C')
        p = sel.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        gaya(p.add_run(jk), 10, True, RGBColor(0xFF, 0xFF, 0xFF))
    atur_baris(t.rows[0], kepala=True)
    no = mulai
    for isian, bentuk in baris_isi:
        r = t.add_row()
        atur_baris(r)
        sel = r.cells
        for s, w in zip(sel, lebar):
            s.width = w
        teks = (str(no) if no else '', isian, bentuk) + ('',) * (len(judul_kolom) - 3)
        for i, (s, x) in enumerate(zip(sel, teks)):
            p = s.paragraphs[0]
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if isinstance(x, tuple):   # pembuka lalu satu butir per pilihan
                gaya(p.add_run(x[0]), 10)
                for b in x[1]:
                    q = s.add_paragraph(style='List Bullet')
                    q.paragraph_format.space_after = Pt(0)
                    q.paragraph_format.left_indent = Cm(0.5)
                    q.paragraph_format.first_line_indent = Cm(-0.35)
                    gaya(q.add_run(b), 10)
            else:
                gaya(p.add_run(x), 10)
        if no:
            no += 1
    return no


def main():
    doc = Document()
    s = doc.sections[0]
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = Cm(29.7), Cm(21.0)
    s.top_margin = s.bottom_margin = Cm(1.8)
    s.left_margin = s.right_margin = Cm(2.0)
    doc.styles['Normal'].font.name = FONT
    doc.styles['Normal'].font.size = Pt(10)

    kris = os.path.join(REPO, 'data/laporan-bnpb/generator/sampul/media/kris-logo.png')
    bnpb = os.path.expanduser('~/.claude/skills/ppt-konsultan/bnpb/assets/proyek-bnpb/logo/sumber-bnpb.png')
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if os.path.exists(kris):
        p.add_run().add_picture(kris, height=Cm(0.8))
        p.add_run('   ')
    if os.path.exists(bnpb):
        p.add_run().add_picture(bnpb, height=Cm(1.1))

    p = doc.add_paragraph()
    gaya(p.add_run('Daftar Isian Aplikasi Respon Bencana BNPB'), 16, True, NAVY)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    gaya(p.add_run('Aplikasi respon.bnpb.go.id mengumpulkan isian di bawah ini dari formulir dan percakapan pelapor, '
                   'per 15 Desember 2026.'), 10.5)
    p = doc.add_paragraph()
    gaya(p.add_run('Mohon Dalops dan Datin memeriksa apakah isian ini sudah pas, masih kurang, atau berlebih.'), 10.5, True)

    no = 1
    for judul, ket, isi in BAGIAN:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        gaya(p.add_run(judul), 12, True, ORANYE)
        if ket:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            gaya(p.add_run(ket), 9.5, warna=ABU)
        no = tabel(doc, isi, no)


    kel = os.path.join(DI, '..', 'keluaran', '04 Landasan Formulir Pelaporan', 'Revisi 5',
                       f'Daftar Isian Aplikasi Respon Bencana BNPB {datetime.date.today():%d%m%y}.docx')
    os.makedirs(os.path.dirname(kel), exist_ok=True)
    doc.save(kel)
    print(os.path.abspath(kel), 'isian:', no - 1)


if __name__ == '__main__':
    main()
