"""Bahan jawaban Kepala BNPB untuk 13 pertanyaan media soal kesiapsiagaan Natal dan Tahun Baru, 21 Desember 2026.

Permintaan pemilik 21 Des 2026: daftar pertanyaan diteruskan lewat WA, "Cari jawaban dan sumber", lalu "coba dalam
format WA", lalu "buat docx". Isi sama dengan catatan/Jawaban 13 Pertanyaan Nataru 211226.md.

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
KELUAR = SINI / 'Revisi 4' / 'Bahan Jawaban Kepala BNPB Kesiapsiagaan Nataru 211226.docx'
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
     ['Prioritas: banjir, tanah longsor, cuaca ekstrem dan angin kencang, serta banjir rob dan gelombang tinggi.',
      'Sejak 1 November terjadi 352 kejadian akibat hujan dan angin di 27 provinsi. Terbanyak di Jawa Barat 54, '
      'Sumatera Utara 49, Jawa Timur 48, Jawa Tengah 37, dan Aceh 29.',
      'Nataru 2024/2025 mencatat 100 kejadian. Nataru 2025/2026 mencatat 131 kejadian dengan 7.165 jiwa mengungsi. '
      'BNPB memperkirakan 8 sampai 11 kejadian per hari selama Nataru.',
      'BMKG menetapkan 16 provinsi siaga hujan lebat untuk 17 sampai 23 Desember. Puncak musim hujan di Jawa, Bali, dan '
      'Nusa Tenggara terjadi pada Januari sampai Februari 2027.'],
     ['DIBI BNPB, 18 Desember 2026',
      'https://tirto.id/daftar-wilayah-16-provinsi-siaga-hujan-deras-nataru-2026-bmkg-ieTW'],
     'Laporan BMKG kepada Kepala BNPB 20 Desember menyebut siaga hujan lebat di 23 provinsi untuk 18 sampai 21 Desember. '
     'Bila angka ini yang dipakai, sebut tanggalnya.'),
    ('Koordinasi BNPB dan BMKG',
     'Bagaimana koordinasi BNPB dan BMKG menjelang libur Nataru agar informasi cuaca dan peringatan dini segera '
     'ditindaklanjuti di daerah?',
     ['BMKG melapor setiap hari kepada Kepala BNPB. BNPB meneruskan peringatan ke BPBD, lalu BPBD '
      'meneruskannya ke kecamatan dan desa.',
      'BNPB menjalankan OMC atas rekomendasi BMKG. Contohnya, BNPB menghentikan OMC Sumatera Utara pada 2 Desember '
      'sesuai rekomendasi BMKG.',
      'BMKG membuka posko 24 jam di Palembang, Lampung, Jakarta, Bandung, Semarang, dan Surabaya.'],
     ['Laporan BMKG kepada Kepala BNPB, 20 Desember 2026',
      'https://www.bmkg.go.id/berita/utama/jelang-libur-akhir-tahun-bmkg-antisipasi-risiko-cuaca-di-jalur-transportasi'],
     ''),
    ('Kesiapan posko, personel, dan alat berat',
     'Apa langkah konkret yang sudah disiapkan BNPB bersama BPBD? Di mana saja posko terpadu disiapkan serta personel '
     'dan alat berat disiagakan?',
     ['Posko siaga BNPB buka 24 jam pada 23 Desember 2026 sampai 3 Januari 2027 dan terhubung ke Posko Operasi Lilin '
      'Polri. Call Center 117 melayani 24 jam.',
      'Pada 10 sampai 16 Desember, BNPB mengirim bantuan ke 38 provinsi dan 504 kab/kota: 66 mobil rescue, 100 truk '
      'tangki air, 34 mobil dapur umum, 73 perahu dan mesin, 50.600 paket makanan siap saji, dan 54.840 selimut.',
      'Gudang Jatiasih menyimpan stok cadangan 53.100 matras, 34.620 selimut, dan 202 tenda.',
      'Provinsi berstatus darurat: Aceh siaga darurat sampai 31 Januari, Riau sampai 31 Januari, Sumatera Barat sampai '
      '18 Januari, Jawa Barat sampai 30 April, DIY sampai 28 Februari, Jawa Timur sampai 2 Mei 2027, dan Sumatera Utara '
      'transisi darurat ke pemulihan sampai 31 Desember 2026.'],
     ['Laporan harian BNPB, 20 Desember 2026', 'Logistik BNPB, 29 November dan 10-16 Desember 2026'],
     'Data jumlah dan lokasi alat berat secara nasional belum ada. Media masih menulis "4 provinsi siaga", angka per '
     '14 Desember.'),
    ('Antisipasi banjir dan longsor di jalur mudik',
     'Bagaimana BNPB berkoordinasi dengan Kementerian PUPR dan Kepolisian untuk menjaga keselamatan pemudik di jalur '
     'rawan banjir dan longsor saat cuaca memburuk?',
     ['BNPB meminta lima dukungan Polri: rekayasa lalu lintas saat jalan tertutup, pembatasan pengunjung di wisata '
      'rawan, pengawalan distribusi bantuan, pengamanan lokasi evakuasi, dan tukar data dengan BNPB.',
      'BPBD menyerahkan daftar titik rawan banjir dan longsor kepada Polri.',
      'Koridor yang perlu diwaspadai: timur Sumatra (Pelalawan, Rokan Hilir, Labuhanbatu Selatan), Pantura (Karawang, '
      'Cirebon, Tegal), dan selatan Jawa (Sukabumi, Cianjur, Banyumas).',
      'Operasi Lilin berlangsung 23 Desember sampai 3 Januari dengan 383.376 personel.'],
     ['https://harianhaluan.id/bnpb-minta-lima-dukungan-polri-selama-operasi-lilin-2026-193988',
      'https://www.cnbcindonesia.com/news/20261211113706-4-793243/korlantas-polri-gelar-operasi-lilin-jelang-nataru-begini-kesiapannya'],
     'Kementerian PUPR sekarang bernama Kementerian PU. Data koordinasi BNPB dengan Kementerian PU belum ada.'),
    ('Keselamatan di destinasi wisata alam',
     'Bagaimana BNPB berkoordinasi dengan pemerintah daerah dan pengelola wisata untuk menjaga keselamatan pengunjung '
     'di pantai, pegunungan, dan air terjun?',
     ['Kemenpar menerbitkan SE Nomor SE/2/HK.01.03/MP/2026. SE ini meminta pengelola membatasi pengunjung sesuai daya '
      'tampung kawasan.',
      'BNPB meminta Polri mengendalikan pengunjung di lokasi berstatus awas sesuai rekomendasi BPBD.',
      'Saat hujan lebat atau gelombang tinggi, pengunjung perlu segera meninggalkan sungai, air terjun, dan pantai.'],
     ['https://www.suara.com/news/2026/12/02/110623/tak-semua-orang-bisa-masuk-tempat-wisata-saat-nataru-simak-aturan-baru-ini',
      'https://www.headline.co.id/167337/bnpb-minta-polri-perkuat-antisipasi-bencana-nataru-2026-2027/'],
     ''),
    ('Operasi Modifikasi Cuaca',
     'Jika diprakirakan terjadi hujan ekstrem, apakah Operasi Modifikasi Cuaca masuk dalam rencana kontingensi '
     'pemerintah untuk melindungi wilayah vital dan jalur mudik utama?',
     ['Ya, OMC masuk rencana sebagai pelengkap. OMC tidak menggantikan normalisasi sungai dan penataan ruang.',
      'Di Aceh, OMC sudah terbang 129 sorti dan menyemai 119.200 kg garam dan kapur tohor dari empat posko, sampai '
      '19 Desember.',
      'OMC Jawa Timur berjalan 10 sampai 31 Desember. BMKG juga menyebut OMC di Sumatera Utara, Sumatera Barat, '
      'Lampung, dan Jawa Barat.',
      'Tim OMC Aceh mencatat pengurangan intensitas hujan sekitar 15 persen (evaluasi sampai 18 Desember).'],
     ['Laporan Tim OMC Aceh, 19 Desember 2026',
      'https://narasi.tv/read/narasi-daily/antisipasi-bencana-libur-nataru-2026-2027-bnpb-dan-bmkg-siapkan-operasi-modifikasi-cuaca'],
     'Angka 15 persen membandingkan hujan sebelum dan selama operasi; hujan alami juga berubah. Sebut sebagai '
     '"pengurangan yang tercatat".'),
    ('Peringatan dini ke ponsel',
     'Saat muncul ancaman bencana, seberapa cepat peringatan dini bisa sampai ke ponsel warga di sekitar lokasi?',
     ['Kanal yang sudah berjalan: aplikasi InfoBMKG, SMS operator lewat Komdigi, dan TV digital. Contoh: SMS '
      'peringatan erupsi Anak Krakatau pada September 2026.',
      'BMKG dan Komdigi masih menjajaki Cell Broadcast, yaitu notifikasi otomatis ke semua ponsel di sekitar lokasi.',
      'Sekitar 2.000 desa belum terjangkau sinyal, jadi BPBD dan perangkat desa tetap meneruskan peringatan secara '
      'langsung.'],
     ['https://www.bnpb.go.id/berita/bukan-sekedar-sinyal-tantangan-komunikasi-di-balik-longsor-dan-banjir-sumatera',
      'https://www.fraksipkb.com/2026/11/27/iman-sukri-peringatan-longsor-harus-sampai-ke-dusun-tanpa-sinyal-di-pacitan/'],
     'Belum ada angka resmi waktu tiba peringatan. Jangan sebut angka detik.'),
    ('Tas siaga di mobil',
     'Apa saja perlengkapan yang sebaiknya dibawa dalam tas siaga bagi keluarga yang bepergian jauh dengan mobil?',
     ['Isi tas siaga BNPB untuk 3 hari: dokumen penting dalam plastik kedap air, uang tunai, air minum dan makanan '
      'tahan lama, obat-obatan dan P3K, senter atau lampu kepala beserta baterai cadangan, powerbank, peluit dan '
      'masker, serta pakaian ganti dan jas hujan.',
      'Khusus perjalanan dengan mobil: isi penuh tangki BBM, bawa selimut dan tali, dan pastikan ban serep siap dipakai.'],
     ['Buku saku BNPB Tanggap Tangkas Tangguh Menghadapi Bencana',
      'https://www.metrotvnews.com/read/N9nCymoX-masyarakat-diajak-punya-tas-siaga-bencana-apa-saja-isinya'],
     ''),
    ('Evakuasi mandiri',
     'Jika pemudik terjebak banjir atau melihat tanda-tanda longsor di lokasi dengan sinyal terbatas, apa tindakan '
     'penyelamatan diri pertama yang harus dilakukan?',
     ['Jangan menembus air yang mengalir atau jalan yang tergenang.',
      'Tinggalkan mobil bila air terus naik, lalu naik ke tempat yang lebih tinggi.',
      'Bila tebing retak, air merembes dari lereng, pohon miring, atau terdengar gemuruh, segera jauhi lereng dan '
      'berhenti di tempat terbuka.',
      'Hubungi 112 atau 117 begitu ponsel mendapat sinyal.'],
     ['Panduan kesiapsiagaan keluarga BNPB'],
     ''),
    ('Mitos atau fakta',
     'Jika air sungai di tempat wisata tiba-tiba keruh sementara langit di lokasi cerah, bermain air masih aman. '
     'Mitos atau fakta?',
     ['MITOS. Air sungai yang tiba-tiba keruh menandakan banjir bandang dari hulu, walaupun langit di lokasi cerah.',
      'Segera keluar dari sungai dan naik ke tempat tinggi.'],
     ['Imbauan BNPB, https://www.cnbcindonesia.com/news/20250318104702-4-619494/bnpb-ingatkan-siaga-evakuasi-jika-muncul-tanda-ini-di-tempat-wisata'],
     ''),
    ('Target kepemimpinan BNPB',
     'Apa target utama yang ingin Bapak capai selama memimpin BNPB, dan perubahan apa yang Bapak harapkan dapat '
     'dirasakan masyarakat?',
     ['Respons bencana dalam hitungan menit, bukan jam.',
      'Keselamatan warga menjadi prioritas utama.',
      'Pusat dan daerah bekerja dengan prinsip KRIS (Kolaborasi, Responsif, Integratif, Sinkronisasi), dengan target '
      'nihil korban jiwa.'],
     ['Pernyataan saat pelantikan 15 Oktober 2026, '
      'https://nasional.kompas.com/read/2026/10/15/16095551/perintah-prabowo-ke-kepala-bnpb-kristomei-sianturi-gas-terus-segera-bertugas'],
     'Draf. Jawaban ini perlu disetujui Kepala BNPB.'),
    ('Pesan penutup',
     'Dalam satu kalimat, apa pesan Bapak agar masyarakat bisa menikmati libur Natal dan Tahun Baru dengan penuh '
     'sukacita sambil tetap waspada?',
     ['"Nikmati libur Natal dan Tahun Baru bersama keluarga, tetapi cek peringatan BMKG sebelum berangkat dan segera '
      'menjauh dari sungai dan lereng saat hujan lebat."'],
     [],
     'Draf. Jawaban ini perlu disetujui Kepala BNPB.'),
    ('Cuaca ekstrem di Jakarta dan sekitarnya (Cindy Permadi, Kompas TV)',
     'Pak Kristomei, Jakarta dan sekitarnya dilanda hujan lebat dan angin kencang selama dua hari terakhir. Apa '
     'pemicunya, dan langkah mitigasi apa yang akan segera dilakukan BNPB bersama pemerintah daerah untuk mencegah '
     'dampaknya meluas?',
     ['Pemicu menurut BMKG: Monsun Asia yang menguat, aktivitas MJO, serta pertemuan dan belokan angin di atas '
      'Jabodetabek. Hujan tertinggi tercatat 155 mm per hari di Jakarta Pusat.',
      'Hujan memuncak pada 20 sampai 21 Desember dan mulai turun pada 22 Desember.',
      'Per 21 Desember pukul 07.00 WIB, 31 RT di Jakarta Timur masih tergenang 40 sampai 100 cm akibat luapan Ciliwung '
      'dan Kali Pulo. BPBD DKI mengerahkan pompa.',
      'Usulan langkah: BNPB siap menggelar OMC bila Pemprov DKI mengajukan dan BMKG merekomendasikan.'],
     ['https://www.antaranews.com/berita/5929721/bmkg-jakarta-masih-berpotensi-hujan-lebat-hingga-senin',
      'https://www.pikiran-rakyat.com/news/pr-0110624168/bpbd-dki-catat-31-rt-terdampak-banjir-jakarta-senin-21-desember-2026-pagi'],
     'Belum ada data OMC Jabodetabek bulan Desember. OMC terakhir di Jabodetabek berlangsung Januari sampai Maret 2026.'),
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
    for lab, isi in (('Batas data', 'DIBI BNPB 18 Desember 2026; laporan harian BNPB 20 Desember 2026; laporan BMKG '
                                    'kepada Kepala BNPB 20 Desember 2026; Tim OMC Aceh 19 Desember 2026'),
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

    judul_bagian(d, '', 'Hal yang perlu dicek sebelum dipakai')
    for b in ('Jumlah provinsi siaga: media menulis 16 provinsi untuk 17 sampai 23 Desember, sedangkan laporan BMKG kepada '
              'Kepala BNPB menyebut 23 provinsi untuk 18 sampai 21 Desember. Pilih satu dan sebut tanggalnya.',
              'Jumlah dan lokasi alat berat secara nasional belum ada di data BNPB.',
              'Data koordinasi BNPB dengan Kementerian PU untuk jalur mudik belum ada.',
              'Data OMC Jabodetabek bulan Desember 2026 belum ada.'):
        butir(d, b)

    KELUAR.parent.mkdir(parents=True, exist_ok=True)
    d.save(KELUAR)
    print(KELUAR)


if __name__ == '__main__':
    main()
