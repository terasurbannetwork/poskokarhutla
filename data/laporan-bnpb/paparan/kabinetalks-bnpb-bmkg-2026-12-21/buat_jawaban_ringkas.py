"""Bahan jawaban Kepala BNPB untuk 13 pertanyaan media soal kesiapsiagaan Natal dan Tahun Baru, 21 Desember 2026.

Permintaan pemilik 21 Des 2026: daftar pertanyaan diteruskan lewat WA, "Cari jawaban dan sumber", lalu "coba dalam
format WA", lalu "buat docx". Versi ringkas, sumber hanya data BNPB dan laporan BMKG kepada Kepala BNPB (pemilik: "sumber kita lah", "lebih ringkas").

Sumber internal: DIBI s.d. 18 Des, laporan harian 20 Des, laporan BMKG kepada Kepala BNPB 20 Des, Tim OMC Aceh 19 Des,
logistik BNPB 29 Nov dan 10-16 Des. Sumber luar: berita yang tautannya tertulis di tiap jawaban.

    py -3.14 data/laporan-bnpb/paparan/kabinetalks-bnpb-bmkg-2026-12-21/buat_jawaban.py
"""
import importlib.util
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

SINI = Path(__file__).resolve().parent
KELUAR = SINI / 'Revisi 5' / 'Bahan Jawaban Kepala BNPB Kesiapsiagaan Nataru 211226.docx'
_s = importlib.util.spec_from_file_location(
    'tpl', SINI.parents[1] / 'insidental/konflik-mimika-2026-12-05/format-pendataan/buat_template.py')
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
para, huruf = T.para, T.huruf
C, J = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.JUSTIFY

# (judul, pertanyaan, butir jawaban, sumber, catatan)
SOAL = [
    ('Ancaman bencana prioritas',
     'Menyambung prakiraan cuaca BMKG, jenis bencana hidrometeorologi apa saja yang menjadi prioritas kesiapsiagaan BNPB '
     'selama libur Nataru?',
     ['Prioritas kesiapsiagaan: banjir, tanah longsor, cuaca ekstrem, dan banjir rob.',
      'Sejak 1 November terjadi 352 kejadian akibat hujan dan angin di 27 provinsi.',
      'BMKG menetapkan Siaga hujan lebat di 23 provinsi untuk 18 sampai 21 Desember.',
      'Berdasarkan dua Nataru terakhir, BNPB memperkirakan 8 sampai 11 kejadian per hari selama Nataru.'],
     ['DIBI BNPB; Laporan BMKG kepada Kepala BNPB, 21 Desember 2026'], ''),
    ('Koordinasi BNPB dan BMKG',
     'Bagaimana koordinasi BNPB dan BMKG menjelang libur Nataru agar informasi cuaca dan peringatan dini segera '
     'ditindaklanjuti di daerah?',
     ['BMKG melapor setiap pagi kepada Kepala BNPB.',
      'BNPB meneruskan peringatan ke BPBD dan Posko Operasi Lilin, lalu BPBD meneruskannya sampai ke desa.',
      'BNPB menggelar OMC atas rekomendasi BMKG.'],
     ['Laporan BMKG kepada Kepala BNPB, 21 Desember 2026; Naskah Kepala BNPB Rakor Operasi Lilin, 14 Desember 2026'], ''),
    ('Kesiapan posko, personel, dan alat berat',
     'Apa langkah konkret yang sudah disiapkan BNPB bersama BPBD? Di mana saja posko terpadu disiapkan serta personel '
     'dan alat berat disiagakan?',
     ['Posko BNPB siaga 24 jam pada 23 Desember 2026 sampai 3 Januari 2027 dan terhubung ke Posko Operasi Lilin. '
      'Call Center 117 melayani 24 jam.',
      'BNPB sudah mengirim bantuan ke 504 kab/kota: 66 mobil rescue, 100 truk tangki air, 34 mobil dapur umum, 73 perahu, '
      'dan 50.600 paket makanan.',
      'Delapan provinsi berstatus darurat: Aceh, Riau, Sumatera Barat, Jawa Barat, Jawa Tengah, DIY, Jawa Timur, dan '
      'Sumatera Utara.'],
     ['Laporan harian BNPB, 21 Desember 2026; Logistik BNPB, 10-16 Desember 2026'],
     'Data jumlah dan lokasi alat berat belum ada.'),
    ('Antisipasi banjir dan longsor di jalur mudik',
     'Bagaimana BNPB berkoordinasi dengan Kementerian PUPR dan Kepolisian untuk menjaga keselamatan pemudik di jalur '
     'rawan banjir dan longsor saat cuaca memburuk?',
     ['BPBD menyerahkan daftar titik rawan kepada Polri.',
      'Saat jalan tertutup, Polri mengalihkan arus, sedangkan BPBD mengerahkan alat berat bersama pengelola jalan.',
      'Jalur yang paling diwaspadai: lintas timur Sumatra, Pantura (Karawang, Cirebon, Tegal), dan selatan Jawa '
      '(Sukabumi, Cianjur, Banyumas).'],
     ['Naskah Kepala BNPB Rakor Operasi Lilin, 14 Desember 2026'], ''),
    ('Keselamatan di destinasi wisata alam',
     'Bagaimana BNPB berkoordinasi dengan pemerintah daerah dan pengelola wisata untuk menjaga keselamatan pengunjung '
     'di pantai, pegunungan, dan air terjun?',
     ['BNPB memberi perhatian khusus untuk Puncak, Dieng, Kota Batu, Pacet, dan Prigen, yang kecamatannya berlevel Awas '
      'hujan.',
      'Bila lokasi wisata terancam, BPBD merekomendasikan pembatasan dan Polri mengatur pengunjung.'],
     ['Naskah Kepala BNPB Rakor Operasi Lilin, 14 Desember 2026'], ''),
    ('Operasi Modifikasi Cuaca',
     'Jika diprakirakan terjadi hujan ekstrem, apakah Operasi Modifikasi Cuaca masuk dalam rencana kontingensi '
     'pemerintah untuk melindungi wilayah vital dan jalur mudik utama?',
     ['Ya, OMC menjadi pelengkap mitigasi.',
      'Sampai 20 Desember, BNPB sudah menerbangkan 134 sorti dengan 124.200 kg bahan semai di Aceh dan Sumatera Utara.',
      'Tim OMC mencatat pengurangan intensitas hujan 17 persen di Aceh.'],
     ['Laporan Tim OMC Aceh, 21 Desember 2026'], ''),
    ('Peringatan dini ke ponsel',
     'Saat muncul ancaman bencana, seberapa cepat peringatan dini bisa sampai ke ponsel warga di sekitar lokasi?',
     ['Peringatan BMKG tersedia di aplikasi InfoBMKG dan media sosial @infobmkg.',
      'BNPB dan BPBD meneruskan peringatan sampai ke desa. Warga dapat menghubungi Call Center 117.'],
     ['Laporan BMKG kepada Kepala BNPB, 21 Desember 2026'],
     'Belum ada angka resmi soal kecepatan peringatan sampai ke ponsel.'),
    ('Tas siaga di mobil',
     'Apa saja perlengkapan yang sebaiknya dibawa dalam tas siaga bagi keluarga yang bepergian jauh dengan mobil?',
     ['Isi tas siaga untuk 3 hari: dokumen penting dalam plastik kedap air, uang tunai, air minum, makanan tahan lama, '
      'obat-obatan, senter, powerbank, peluit, dan pakaian ganti.',
      'Sebelum berangkat, isi penuh tangki BBM dan bawa selimut.'],
     ['Buku saku BNPB Tanggap Tangkas Tangguh Menghadapi Bencana'], ''),
    ('Evakuasi mandiri',
     'Jika pemudik terjebak banjir atau melihat tanda-tanda longsor di lokasi dengan sinyal terbatas, apa tindakan '
     'penyelamatan diri pertama yang harus dilakukan?',
     ['Jangan menembus air yang mengalir. Tinggalkan mobil bila air terus naik.',
      'Bila debit sungai naik tiba-tiba atau lereng retak, segera jauhi sungai dan lereng, lalu naik ke tempat tinggi.'],
     ['Laporan BMKG kepada Kepala BNPB, 21 Desember 2026; Buku saku BNPB'], ''),
    ('Mitos atau fakta',
     'Jika air sungai di tempat wisata tiba-tiba keruh sementara langit di lokasi cerah, bermain air masih aman. '
     'Mitos atau fakta?',
     ['MITOS. Air sungai yang tiba-tiba keruh menandakan hujan lebat di hulu dan bisa berujung banjir bandang. Segera '
      'keluar dari sungai.'],
     ['Laporan BMKG kepada Kepala BNPB, 21 Desember 2026; Buku saku BNPB'], ''),
    ('Target kepemimpinan BNPB',
     'Apa target utama yang ingin Bapak capai selama memimpin BNPB, dan perubahan apa yang Bapak harapkan dapat '
     'dirasakan masyarakat?',
     ['Respons bencana dalam hitungan menit, keselamatan warga sebagai prioritas utama, dan target nihil korban jiwa '
      'lewat prinsip KRIS.'],
     ['Pernyataan Kepala BNPB saat pelantikan, 15 Oktober 2026'], 'Draf. Jawaban ini perlu disetujui Kepala BNPB.'),
    ('Pesan penutup',
     'Dalam satu kalimat, apa pesan Bapak agar masyarakat bisa menikmati libur Natal dan Tahun Baru dengan penuh '
     'sukacita sambil tetap waspada?',
     ['"Nikmati libur bersama keluarga, cek peringatan BMKG sebelum berangkat, dan segera jauhi sungai dan lereng saat '
      'hujan lebat."'],
     [], 'Draf. Jawaban ini perlu disetujui Kepala BNPB.'),
    ('Cuaca ekstrem di Jakarta dan sekitarnya (Cindy Permadi, Kompas TV)',
     'Pak Kristomei, Jakarta dan sekitarnya dilanda hujan lebat dan angin kencang selama dua hari terakhir. Apa '
     'pemicunya, dan langkah mitigasi apa yang akan segera dilakukan BNPB bersama pemerintah daerah untuk mencegah '
     'dampaknya meluas?',
     ['BMKG menetapkan Siaga hujan lebat untuk DKI Jakarta pada 18 sampai 21 Desember.',
      'Per 21 Desember, banjir berdampak pada 2.770 jiwa di 96 RT dan 109 jiwa mengungsi. Sebagian genangan sudah surut.',
      'BPBD DKI menangani genangan dan pengungsi. BNPB siap mendukung logistik, juga OMC bila Pemprov DKI mengajukan dan '
      'BMKG merekomendasikan.'],
     ['Laporan harian BNPB, 21 Desember 2026; Laporan BMKG kepada Kepala BNPB, 21 Desember 2026'],
     'Penjelasan pemicu cuacanya sebaiknya merujuk BMKG.'),
]


def butir(d, teks, pt=T.PT_ISI, miring=False, sesudah=2):
    p = para(d, sesudah=sesudah)
    p.alignment = J
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(0.6))
    huruf(p.add_run('•\t'), pt)
    huruf(p.add_run(teks), pt, miring=miring)
    return p


def judul_bagian(d, nomor, teks):
    # tanpa ganti halaman: 13 jawaban pendek dibaca beruntun
    p = para(d, f'{nomor}.  {teks.upper()}' if nomor else teks.upper(), 10, True, sebelum=10, sesudah=3)
    p.paragraph_format.keep_with_next = True


def label(d, teks, isi='', miring=False, sebelum=3):
    p = para(d, sebelum=sebelum, sesudah=2)
    p.paragraph_format.keep_with_next = True
    p.alignment = J
    huruf(p.add_run(teks), T.PT_ISI, True)
    if isi:
        huruf(p.add_run(isi), T.PT_ISI, miring=miring)
    return p


def main():
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.8); s.top_margin = Cm(1.5); s.bottom_margin = Cm(1.5)
    T.kepala_halaman(s)
    # kop hanya nama badan, tanpa unit Pusdalops (pemilik 21 Des 2026: "kok pusdalops sih", "kopnya")
    for sel in s.header.tables[0].rows[0].cells:
        for q in list(sel.paragraphs):
            if 'PUSAT PENGENDALIAN OPERASI' in q.text:
                q._element.getparent().remove(q._element)

    para(d, 'BAHAN JAWABAN KEPALA BNPB', 12, True, rata=C, sebelum=6, sesudah=0)
    para(d, 'KESIAPSIAGAAN NATAL DAN TAHUN BARU 2026/2027', 12, True, rata=C, sesudah=8)
    for lab, isi in (('Batas data', 'DIBI BNPB 18 Desember 2026; laporan harian BNPB 21 Desember 2026; laporan BMKG '
                                    'kepada Kepala BNPB 21 Desember 2026; laporan Tim OMC Aceh 21 Desember 2026'),
                     ('Catatan', 'Prakiraan dan peringatan cuaca mengikuti BMKG; BNPB tidak menyampaikan prakiraan sendiri')):
        p = para(d, sesudah=1)
        p.paragraph_format.left_indent = Cm(2.6)
        p.paragraph_format.first_line_indent = Cm(-2.6)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(2.6))
        huruf(p.add_run(lab), T.PT_ISI, True); huruf(p.add_run(f'\t: {isi}'), T.PT_ISI)
    para(d, sesudah=4)

    for n, (judul, tanya, jawab, sumber, catatan) in enumerate(SOAL, 1):
        judul_bagian(d, str(n), judul)
        label(d, 'Pertanyaan: ', tanya, miring=True, sebelum=0)
        label(d, 'Jawaban')
        for b in jawab:
            butir(d, b)
        if sumber:
            label(d, 'Sumber')
            for b in sumber:
                butir(d, b, pt=T.PT_TABEL)
        if catatan:
            label(d, 'Catatan: ', catatan, miring=True)

    KELUAR.parent.mkdir(parents=True, exist_ok=True)
    d.save(KELUAR)
    print(KELUAR)


if __name__ == '__main__':
    main()
